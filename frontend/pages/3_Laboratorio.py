import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import io
import csv

st.set_page_config(page_title="Laboratorio", layout="wide")

# Verificar autenticación y rol
if "access_token" not in st.session_state:
    st.switch_page("streamlit_app.py")


def get_role_name():
    user = st.session_state.get("user") or {}
    rol = user.get("rol")
    if isinstance(rol, dict):
        return rol.get("nombre", "")
    return user.get("rol_nombre") or user.get("role") or ""


# Verificar rol de laboratorio (manejar cuando no hay user en sesión)
user = st.session_state.get("user") or {}

rol_obj = user.get("rol")
if isinstance(rol_obj, dict):
    user_role = rol_obj.get("nombre", "")
else:
    user_role = (
        user.get("rol_nombre")
        or user.get("role")
        or ""
    )


if user_role not in ["Personal de Laboratorio", "Administrador del Sistema"]:
    st.error("❌ No tiene permisos para acceder a este módulo")
    st.stop()


st.markdown("<h1 class='main-header'>🔬 Módulo de Laboratorio Clínico</h1>", unsafe_allow_html=True)

API_BASE_URL = st.secrets.get("API_BASE_URL", "http://localhost:8000")
headers = {"Authorization": f"Bearer {st.session_state.access_token}"}

# Tabs principales
tab1, tab2, tab3, tab4 = st.tabs(["📋 Muestras Pendientes", "📊 Registrar Resultados", "📁 Carga Masiva", "✅ Resultados Completados"])

with tab1:
    st.markdown("### 📦 Muestras por Procesar")
    
    try:
        response = requests.get(
            f"{API_BASE_URL}/laboratory/samples?estado=Recibida,En Proceso",
            headers=headers
        )
        
        if response.status_code == 200:
            samples = response.json()
            
            if samples:
                for sample in samples:
                    with st.container():
                        col1, col2, col3 = st.columns([3, 2, 1])
                        
                        with col1:
                            st.markdown(f"**Muestra:** {sample['codigo_muestra']}")
                            st.markdown(f"**Paciente:** {sample.get('paciente_nombre', 'N/A')}")
                            st.markdown(f"**Examen:** {sample.get('tipo_examen', 'N/A')}")
                        
                        with col2:
                            st.markdown(f"**Recibida:** {sample['fecha_recepcion']}")
                            st.markdown(f"**Estado:** {sample['estado']}")
                        
                        with col3:
                            if st.button("Procesar", key=f"process_{sample['id']}"):
                                # Cambiar estado a "En Proceso"
                                update_data = {"estado": "En Proceso"}
                                update_response = requests.put(
                                    f"{API_BASE_URL}/laboratory/samples/{sample['id']}",
                                    headers=headers,
                                    json=update_data
                                )
                                
                                if update_response.status_code == 200:
                                    st.success("Muestra en procesamiento")
                                    st.rerun()
                                else:
                                    st.error("Error al actualizar estado")
                        
                        st.markdown("---")
            else:
                st.info("No hay muestras pendientes")
        else:
            st.error("Error al cargar muestras")
    except Exception as e:
        st.error(f"Error: {str(e)}")

with tab2:
    st.markdown("### 📝 Registrar Resultados")
    
    # Seleccionar muestra
    try:
        samples_response = requests.get(
            f"{API_BASE_URL}/laboratory/samples?estado=Recibida,En Proceso",
            headers=headers
        )
        
        if samples_response.status_code == 200:
            samples = samples_response.json()
            
            if samples:
                sample_options = {f"{s['codigo_muestra']} - {s.get('paciente_nombre', '')}": s['id'] for s in samples}
                selected_sample = st.selectbox("Seleccionar Muestra", list(sample_options.keys()))
                
                if selected_sample:
                    sample_id = sample_options[selected_sample]
                    selected_sample_data = next(s for s in samples if s['id'] == sample_id)
                    
                    st.markdown(f"**Paciente:** {selected_sample_data.get('paciente_nombre', '')}")
                    st.markdown(f"**Examen:** {selected_sample_data.get('tipo_examen', '')}")
                    
                    # Formulario para resultados
                    with st.form("results_form"):
                        st.markdown("#### Resultados del Análisis")
                        
                        # Puedes agregar más campos según el tipo de examen
                        resultado = st.text_area("Resultado", height=150, 
                                               placeholder="Ingrese los resultados del análisis...")
                        valores_referencia = st.text_input("Valores de Referencia")
                        
                        estado_resultado = st.selectbox(
                            "Estado del Resultado",
                            ["Normal", "Anormal", "Crítico"]
                        )
                        
                        observaciones = st.text_area("Observaciones", height=100)
                        
                        submit = st.form_submit_button("💾 Guardar Resultados")
                        
                        if submit:
                            if not resultado:
                                st.error("Por favor ingrese el resultado")
                            else:
                                result_data = {
                                    "muestra_id": sample_id,
                                    "nombre_examen": selected_sample_data.get('tipo_examen', 'Análisis'),
                                    "resultado": resultado,
                                    "valores_referencia": valores_referencia,
                                    "estado": estado_resultado,
                                    "observaciones": observaciones
                                }
                                
                                try:
                                    response = requests.post(
                                        f"{API_BASE_URL}/laboratory/results",
                                        headers=headers,
                                        json=result_data
                                    )
                                    
                                    if response.status_code == 200:
                                        st.success("✅ Resultados guardados exitosamente")
                                        st.info("📧 Se ha notificado al paciente y/o empresa")
                                    else:
                                        st.error(f"Error: {response.text}")
                                except Exception as e:
                                    st.error(f"Error: {str(e)}")
            else:
                st.info("No hay muestras para procesar")
        else:
            st.error("Error al cargar muestras")
    except Exception as e:
        st.error(f"Error: {str(e)}")

with tab3:
    st.markdown("### 📁 Carga Masiva de Resultados (CSV)")
    
    uploaded_file = st.file_uploader("Seleccionar archivo CSV", type=["csv"])
    
    if uploaded_file is not None:
        # Leer y mostrar vista previa
        df = pd.read_csv(uploaded_file)
        st.markdown("#### Vista Previa del CSV")
        st.dataframe(df.head())
        
        if st.button("📤 Procesar Archivo"):
            try:
                # Convertir a bytes para enviar
                csv_bytes = uploaded_file.getvalue()
                
                files = {"file": ("results.csv", csv_bytes, "text/csv")}
                
                response = requests.post(
                    f"{API_BASE_URL}/laboratory/upload-csv",
                    headers=headers,
                    files=files
                )
                
                if response.status_code == 200:
                    result = response.json()
                    st.success(f"✅ {result['message']}")
                    st.info(f"📊 Procesados: {result['processed']}, Fallidos: {result.get('failed', 0)}")
                else:
                    st.error(f"Error: {response.text}")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    
    # Mostrar plantilla de CSV
    with st.expander("📋 Plantilla de CSV"):
        st.markdown("""
        Formato requerido para el CSV:
        
        ```csv
        muestra_id,nombre_examen,resultado,valores_referencia,estado,observaciones
        1,Hemograma Completo,"Leucocitos: 7.5 x10^3/μL","4.5-11.0 x10^3/μL",Normal,
        2,Glicemia en Ayunas,95 mg/dL,70-100 mg/dL,Normal,
        3,Colesterol Total,210 mg/dL,"<200 mg/dL",Anormal,"Controlar dieta"
        ```
        """)

with tab4:
    st.markdown("### ✅ Resultados Completados")
    
    # Filtros
    col1, col2 = st.columns(2)
    
    with col1:
        start_date = st.date_input("Fecha desde", datetime.now().replace(day=1))
    
    with col2:
        end_date = st.date_input("Fecha hasta", datetime.now())
    
    if st.button("Filtrar"):
        try:
            # En una implementación real, aquí filtrarías por fecha
            response = requests.get(
                f"{API_BASE_URL}/laboratory/samples?estado=Completada",
                headers=headers
            )
            
            if response.status_code == 200:
                samples = response.json()
                
                if samples:
                    df = pd.DataFrame(samples)
                    st.dataframe(df, use_container_width=True)
                    
                    # Opción de exportar
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="📥 Exportar a CSV",
                        data=csv,
                        file_name=f"resultados_laboratorio_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv"
                    )
                else:
                    st.info("No hay resultados completados en el período seleccionado")
            else:
                st.error("Error al cargar resultados")
        except Exception as e:
            st.error(f"Error: {str(e)}")