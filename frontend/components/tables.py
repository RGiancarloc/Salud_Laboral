"""
Componentes de tablas y visualización de datos
"""
import streamlit as st
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

class DataTables:
    """Componentes para mostrar datos en tablas"""
    
    @staticmethod
    def styled_dataframe(
        data: List[Dict],
        columns: List[str] = None,
        hide_index: bool = True,
        use_container_width: bool = True,
        height: int = 400
    ) -> None:
        """
        Muestra DataFrame con estilos mejorados
        
        Args:
            data: Lista de diccionarios con datos
            columns: Columnas a mostrar (si None, muestra todas)
            hide_index: Oculta índice
            use_container_width: Usa ancho completo
            height: Altura de la tabla
        """
        if not data:
            st.info("📭 No hay datos para mostrar")
            return
        
        df = pd.DataFrame(data)
        
        if columns:
            df = df[columns]
        
        # Formatear fechas
        date_columns = df.select_dtypes(include=['datetime64']).columns
        for col in date_columns:
            df[col] = df[col].dt.strftime('%Y-%m-%d %H:%M')
        
        # Mostrar tabla
        st.dataframe(
            df,
            hide_index=hide_index,
            use_container_width=use_container_width,
            height=height
        )
    
    @staticmethod
    def interactive_table(
        data: List[Dict],
        key: str = "table",
        selection_mode: str = "single-row",
        editable: bool = False
    ) -> Optional[Dict]:
        """
        Tabla interactiva con selección
        
        Args:
            data: Lista de diccionarios
            key: Clave única para el widget
            selection_mode: Modo de selección
            editable: Si es editable
        
        Returns:
            Fila seleccionada o None
        """
        import streamlit_aggrid as ag
        
        if not data:
            st.info("📭 No hay datos para mostrar")
            return None
        
        df = pd.DataFrame(data)
        
        # Configurar columnas AgGrid
        gb = ag.GridOptionsBuilder.from_dataframe(df)
        gb.configure_selection(selection_mode)
        gb.configure_pagination(paginationAutoPageSize=True)
        
        if editable:
            gb.configure_default_column(editable=True)
        
        grid_options = gb.build()
        
        # Mostrar tabla
        grid_response = ag.AgGrid(
            df,
            gridOptions=grid_options,
            data_return_mode='AS_INPUT',
            update_mode='MODEL_CHANGED',
            fit_columns_on_grid_load=True,
            key=key
        )
        
        # Obtener selección
        selected = grid_response['selected_rows']
        
        if len(selected) > 0:
            return selected[0].to_dict()
        
        return None
    
    @staticmethod
    def status_badges(status_data: List[Dict], status_column: str = "estado") -> None:
        """
        Muestra badges de estado
        
        Args:
            status_data: Datos con columna de estado
            status_column: Nombre de la columna de estado
        """
        if not status_data:
            return
        
        # Contar por estado
        df = pd.DataFrame(status_data)
        status_counts = df[status_column].value_counts().to_dict()
        
        # Definir colores por estado
        status_colors = {
            'Pendiente': 'yellow',
            'Completado': 'green',
            'En Proceso': 'blue',
            'Cancelado': 'red',
            'Aprobado': 'green',
            'Rechazado': 'red',
            'Activo': 'green',
            'Inactivo': 'gray'
        }
        
        # Mostrar badges
        cols = st.columns(len(status_counts))
        for idx, (status, count) in enumerate(status_counts.items()):
            color = status_colors.get(status, 'gray')
            
            with cols[idx]:
                st.markdown(
                    f"""
                    <div style="
                        background-color: {color};
                        color: white;
                        padding: 8px 16px;
                        border-radius: 20px;
                        text-align: center;
                        font-weight: bold;
                    ">
                    {status}: {count}
                    </div>
                    """,
                    unsafe_allow_html=True
                )
    
    @staticmethod
    def patient_admissions_table(patient_id: int, api_url: str, headers: dict) -> None:
        """Tabla especializada para admisiones de paciente"""
        try:
            import requests
            
            response = requests.get(
                f"{api_url}/patients/{patient_id}/admissions",
                headers=headers
            )
            
            if response.status_code == 200:
                admissions = response.json()
                
                if admissions:
                    # Transformar datos
                    table_data = []
                    for adm in admissions:
                        table_data.append({
                            "ID": adm.get("id"),
                            "Fecha": adm.get("fecha_admision"),
                            "Motivo": adm.get("motivo", ""),
                            "Estado": adm.get("estado"),
                            "Total": f"S/. {adm.get('total', 0):.2f}",
                            "Empresa": adm.get("empresa_nombre", "")
                        })
                    
                    DataTables.styled_dataframe(
                        table_data,
                        columns=["ID", "Fecha", "Motivo", "Estado", "Total", "Empresa"]
                    )
                else:
                    st.info("📭 No hay admisiones registradas")
            else:
                st.error("❌ Error al cargar admisiones")
                
        except Exception as e:
            st.error(f"⚠️ Error: {str(e)}")
    
    @staticmethod
    def billing_table(api_url: str, headers: dict, status_filter: str = None) -> None:
        """Tabla especializada para facturación"""
        try:
            import requests
            
            params = {}
            if status_filter:
                params["estado"] = status_filter
            
            response = requests.get(
                f"{api_url}/billing/invoices",
                params=params,
                headers=headers
            )
            
            if response.status_code == 200:
                invoices = response.json()
                
                if invoices:
                    # Transformar datos
                    table_data = []
                    for inv in invoices:
                        table_data.append({
                            "Factura": inv.get("fullNumber"),
                            "Paciente": inv.get("patientName"),
                            "Empresa": inv.get("companyName"),
                            "Total": f"S/. {inv.get('total', 0):.2f}",
                            "Pagado": f"S/. {inv.get('paidAmount', 0):.2f}",
                            "Pendiente": f"S/. {inv.get('remainingAmount', 0):.2f}",
                            "Estado": inv.get("status"),
                            "Vencimiento": inv.get("dueDate")
                        })
                    
                    DataTables.styled_dataframe(table_data)
                    
                    # Resumen financiero
                    total_general = sum(inv.get("total", 0) for inv in invoices)
                    total_pagado = sum(inv.get("paidAmount", 0) for inv in invoices)
                    total_pendiente = sum(inv.get("remainingAmount", 0) for inv in invoices)
                    
                    col1, col2, col3 = st.columns(3)
                    col1.metric("💰 Total General", f"S/. {total_general:.2f}")
                    col2.metric("💳 Total Pagado", f"S/. {total_pagado:.2f}")
                    col3.metric("⏳ Total Pendiente", f"S/. {total_pendiente:.2f}")
                    
                else:
                    st.info("📭 No hay facturas para mostrar")
            else:
                st.error("❌ Error al cargar facturas")
                
        except Exception as e:
            st.error(f"⚠️ Error: {str(e)}")
    
    @staticmethod
    def laboratory_samples_table(api_url: str, headers: dict, estado: str = "Recibida,En Proceso") -> None:
        """Tabla especializada para muestras de laboratorio"""
        try:
            import requests
            
            response = requests.get(
                f"{api_url}/laboratory/samples",
                params={"estado": estado},
                headers=headers
            )
            
            if response.status_code == 200:
                samples = response.json()
                
                if samples:
                    # Transformar datos
                    table_data = []
                    for sample in samples:
                        table_data.append({
                            "Muestra": sample.get("codigo_muestra"),
                            "Paciente": sample.get("paciente"),
                            "DNI": sample.get("dni"),
                            "Examen": sample.get("examen"),
                            "Estado": sample.get("estado"),
                            "Recepción": sample.get("fecha_recepcion"),
                            "Empresa": sample.get("empresa")
                        })
                    
                    DataTables.styled_dataframe(
                        table_data,
                        columns=["Muestra", "Paciente", "DNI", "Examen", "Estado", "Recepción", "Empresa"]
                    )
                    
                    # Contadores por estado
                    status_counts = {}
                    for sample in samples:
                        status = sample.get("estado")
                        status_counts[status] = status_counts.get(status, 0) + 1
                    
                    st.markdown("### 📊 Distribución por Estado")
                    cols = st.columns(len(status_counts))
                    for idx, (status, count) in enumerate(status_counts.items()):
                        with cols[idx]:
                            st.metric(f"🔬 {status}", count)
                    
                else:
                    st.info("📭 No hay muestras para mostrar")
            else:
                st.error("❌ Error al cargar muestras")
                
        except Exception as e:
            st.error(f"⚠️ Error: {str(e)}")

# Instancia global
tables = DataTables()