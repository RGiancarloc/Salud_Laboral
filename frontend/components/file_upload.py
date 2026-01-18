"""
Componente para carga de archivos
"""
import streamlit as st
import requests
import os
import tempfile
from typing import List, Dict, Optional
from components.auth import auth_manager

class FileUploader:
    """Componente para subida de archivos"""
    
    def __init__(self, api_url: str = None):
        self.api_url = api_url or st.session_state.get("api_url", "http://localhost:8000")
        self.headers = {"Authorization": f"Bearer {auth_manager.get_token()}"}
    
    def upload_component(
        self,
        label: str = "Subir Archivo",
        accept_types: List[str] = None,
        max_size_mb: int = 10,
        patient_id: int = None,
        admission_id: int = None,
        document_type: str = "General"
    ) -> Optional[Dict]:
        """
        Componente para subir archivos
        
        Args:
            label: Etiqueta del componente
            accept_types: Tipos de archivo aceptados (['.pdf', '.jpg', '.png'])
            max_size_mb: Tamaño máximo en MB
            patient_id: ID del paciente asociado
            admission_id: ID de la admisión asociada
            document_type: Tipo de documento
        
        Returns:
            Dict con información del archivo subido o None
        """
        if accept_types is None:
            accept_types = [".pdf", ".jpg", ".jpeg", ".png", ".doc", ".docx"]
        
        st.markdown(f"### 📎 {label}")
        
        uploaded_file = st.file_uploader(
            f"Seleccione archivo (max {max_size_mb}MB)",
            type=[ext.replace(".", "") for ext in accept_types],
            key=f"upload_{patient_id}_{admission_id}"
        )
        
        if uploaded_file is not None:
            # Validar tamaño
            file_size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
            
            if file_size_mb > max_size_mb:
                st.error(f"⚠️ Archivo muy grande. Máximo permitido: {max_size_mb}MB")
                return None
            
            # Mostrar información del archivo
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Nombre", uploaded_file.name)
            with col2:
                st.metric("Tamaño", f"{file_size_mb:.2f} MB")
            with col3:
                st.metric("Tipo", uploaded_file.type)
            
            # Descripción del archivo
            description = st.text_area(
                "Descripción del archivo",
                placeholder="Describa el contenido del archivo...",
                key=f"desc_{uploaded_file.name}"
            )
            
            # Botón de subida
            if st.button("🚀 Subir Archivo", key=f"btn_{uploaded_file.name}"):
                return self.upload_file(
                    uploaded_file,
                    description=description,
                    patient_id=patient_id,
                    admission_id=admission_id,
                    document_type=document_type
                )
        
        return None
    
    def upload_file(
        self,
        file,
        description: str = "",
        patient_id: int = None,
        admission_id: int = None,
        document_type: str = "General"
    ) -> Optional[Dict]:
        """Sube archivo al servidor"""
        try:
            # Crear archivo temporal
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.name)[1]) as tmp_file:
                tmp_file.write(file.getvalue())
                tmp_path = tmp_file.name
            
            # Preparar datos
            files = {"file": (file.name, open(tmp_path, "rb"), file.type)}
            data = {
                "description": description,
                "document_type": document_type
            }
            
            if patient_id:
                data["patient_id"] = str(patient_id)
            if admission_id:
                data["admission_id"] = str(admission_id)
            
            # Enviar archivo
            response = requests.post(
                f"{self.api_url}/upload/",
                files=files,
                data=data,
                headers=self.headers
            )
            
            # Limpiar archivo temporal
            os.unlink(tmp_path)
            
            if response.status_code == 200:
                st.success("✅ Archivo subido exitosamente")
                return response.json()
            else:
                st.error(f"❌ Error al subir archivo: {response.text}")
                return None
                
        except Exception as e:
            st.error(f"⚠️ Error al subir archivo: {str(e)}")
            return None
    
    def multiple_upload_component(
        self,
        label: str = "Subir Múltiples Archivos",
        max_files: int = 5,
        **kwargs
    ) -> List[Dict]:
        """Componente para subir múltiples archivos"""
        st.markdown(f"### 📚 {label}")
        
        uploaded_files = st.file_uploader(
            f"Seleccione hasta {max_files} archivos",
            accept_multiple_files=True,
            key=f"multi_upload_{kwargs.get('patient_id', '')}"
        )
        
        results = []
        
        if uploaded_files:
            if len(uploaded_files) > max_files:
                st.error(f"⚠️ Máximo {max_files} archivos permitidos")
                return results
            
            # Mostrar resumen
            st.info(f"📊 {len(uploaded_files)} archivos seleccionados")
            
            # Barra de progreso para subida múltiple
            progress_bar = st.progress(0)
            
            for i, file in enumerate(uploaded_files):
                st.markdown(f"**Archivo {i+1}: {file.name}**")
                
                result = self.upload_file(file, **kwargs)
                if result:
                    results.append(result)
                
                # Actualizar progreso
                progress_bar.progress((i + 1) / len(uploaded_files))
            
            if results:
                st.success(f"✅ {len(results)} archivos subidos exitosamente")
        
        return results
    
    def display_attachments(self, attachments: List[Dict]):
        """Muestra lista de archivos adjuntos"""
        if not attachments:
            st.info("📭 No hay archivos adjuntos")
            return
        
        st.markdown("### 📎 Archivos Adjuntos")
        
        for i, attachment in enumerate(attachments):
            with st.expander(f"📄 {attachment.get('nombre_archivo', f'Archivo {i+1}')}"):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"**Tipo:** {attachment.get('tipo_archivo', 'N/A')}")
                    st.markdown(f"**Descripción:** {attachment.get('descripcion', 'Sin descripción')}")
                    st.markdown(f"**Subido:** {attachment.get('created_at', 'N/A')}")
                
                with col2:
                    if st.button("⬇️ Descargar", key=f"download_{attachment.get('id', i)}"):
                        self.download_file(attachment.get('url_archivo'))
    
    def download_file(self, file_url: str):
        """Descarga archivo desde URL"""
        try:
            response = requests.get(file_url, stream=True)
            
            if response.status_code == 200:
                # Extraer nombre de archivo de la URL
                filename = file_url.split("/")[-1]
                
                # Crear botón de descarga en Streamlit
                st.download_button(
                    label=f"Descargar {filename}",
                    data=response.content,
                    file_name=filename,
                    mime=response.headers.get('content-type', 'application/octet-stream')
                )
            else:
                st.error("❌ No se pudo descargar el archivo")
                
        except Exception as e:
            st.error(f"⚠️ Error al descargar: {str(e)}")

# Instancia global
file_uploader = FileUploader()