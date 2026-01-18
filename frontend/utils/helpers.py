"""
Funciones auxiliares y helpers para el frontend
"""
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
import json
from typing import Dict, List, Optional, Any, Union
import re
import hashlib

class Helpers:
    """Clase con funciones auxiliares"""
    
    @staticmethod
    def format_date(date_str: str, format: str = "%d/%m/%Y") -> str:
        """Formatea fecha a string"""
        if not date_str:
            return ""
        
        try:
            if isinstance(date_str, str):
                # Intentar diferentes formatos
                for fmt in ["%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%d/%m/%Y", "%d-%m-%Y"]:
                    try:
                        date_obj = datetime.strptime(date_str, fmt)
                        return date_obj.strftime(format)
                    except:
                        continue
                return date_str
            elif isinstance(date_str, (datetime, date)):
                return date_str.strftime(format)
            else:
                return str(date_str)
        except:
            return date_str
    
    @staticmethod
    def parse_date(date_str: str) -> Optional[date]:
        """Convierte string a fecha"""
        if not date_str:
            return None
        
        try:
            # Intentar diferentes formatos
            for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"]:
                try:
                    return datetime.strptime(date_str, fmt).date()
                except:
                    continue
            return None
        except:
            return None
    
    @staticmethod
    def calculate_age(birth_date: Union[str, date]) -> Optional[int]:
        """Calcula edad a partir de fecha de nacimiento"""
        try:
            if isinstance(birth_date, str):
                birth_date = Helpers.parse_date(birth_date)
            
            if not birth_date:
                return None
            
            today = date.today()
            age = today.year - birth_date.year
            
            # Ajustar si aún no ha pasado el cumpleaños este año
            if (today.month, today.day) < (birth_date.month, birth_date.day):
                age -= 1
            
            return age
        except:
            return None
    
    @staticmethod
    def validate_dni(dni: str) -> bool:
        """Valida formato de DNI peruano (8 dígitos)"""
        return bool(re.match(r'^\d{8}$', dni))
    
    @staticmethod
    def validate_ruc(ruc: str) -> bool:
        """Valida formato de RUC peruano (11 dígitos)"""
        return bool(re.match(r'^\d{11}$', ruc))
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Valida formato de email"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Valida formato de teléfono peruano"""
        # Acepta 9 dígitos, puede empezar con 9 o código de área
        pattern = r'^(\+51\s?)?9\d{8}$|^\d{9}$'
        return bool(re.match(pattern, phone.replace(" ", "")))
    
    @staticmethod
    def format_currency(amount: float) -> str:
        """Formatea cantidad como moneda peruana"""
        try:
            return f"S/. {amount:,.2f}"
        except:
            return f"S/. {amount}"
    
    @staticmethod
    def parse_currency(currency_str: str) -> float:
        """Convierte string de moneda a float"""
        try:
            # Remover símbolos y espacios
            clean_str = re.sub(r'[^\d.,-]', '', currency_str)
            # Reemplazar coma por punto si es necesario
            clean_str = clean_str.replace(',', '.')
            return float(clean_str)
        except:
            return 0.0
    
    @staticmethod
    def calculate_igv(amount: float, igv_percentage: float = 18.0) -> Dict[str, float]:
        """Calcula IGV y subtotal"""
        try:
            subtotal = amount / (1 + igv_percentage / 100)
            igv = amount - subtotal
            
            return {
                "subtotal": round(subtotal, 2),
                "igv": round(igv, 2),
                "total": round(amount, 2)
            }
        except:
            return {"subtotal": 0, "igv": 0, "total": 0}
    
    @staticmethod
    def generate_sample_code(prefix: str = "MUESTRA") -> str:
        """Genera código único para muestra"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        random_num = np.random.randint(1000, 9999)
        return f"{prefix}-{timestamp}-{random_num}"
    
    @staticmethod
    def generate_invoice_number(tipo: str = "B", serie: str = "001") -> str:
        """Genera número de factura/boleta"""
        # En producción, esto vendría de una secuencia en BD
        timestamp = datetime.now().strftime("%Y%m")
        sequential = np.random.randint(100000, 999999)
        return f"{tipo}{serie}-{timestamp}-{sequential}"
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Genera hash de contraseña (simplificado)"""
        # En producción usar bcrypt o similar
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def get_status_color(status: str) -> str:
        """Devuelve color según estado"""
        colors = {
            'Pendiente': '#fbbf24',  # Amarillo
            'Completado': '#10b981',  # Verde
            'En Proceso': '#3b82f6',  # Azul
            'Cancelado': '#ef4444',   # Rojo
            'Aprobado': '#10b981',    # Verde
            'Rechazado': '#ef4444',   # Rojo
            'Activo': '#10b981',      # Verde
            'Inactivo': '#6b7280',    # Gris
            'Pagada': '#10b981',      # Verde
            'Vencida': '#ef4444',     # Rojo
            'Recibida': '#fbbf24',    # Amarillo
            'En Camino': '#3b82f6',   # Azul
            'En Revisión': '#8b5cf6', # Violeta
        }
        return colors.get(status, '#6b7280')
    
    @staticmethod
    def display_status_badge(status: str, show_label: bool = True):
        """Muestra badge de estado con color"""
        color = Helpers.get_status_color(status)
        
        badge_html = f"""
        <span style="
            background-color: {color};
            color: white;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 0.9em;
            font-weight: bold;
        ">
        {status if show_label else ''}
        </span>
        """
        
        st.markdown(badge_html, unsafe_allow_html=True)
    
    @staticmethod
    def create_progress_tracker(steps: List[Dict], current_step: int):
        """Crea visualización de progreso multi-paso"""
        cols = st.columns(len(steps))
        
        for i, step in enumerate(steps):
            with cols[i]:
                if i < current_step:
                    # Paso completado
                    st.markdown(f"✅ **{step['label']}**")
                    st.caption(step.get('description', ''))
                elif i == current_step:
                    # Paso actual
                    st.markdown(f"🔵 **{step['label']}**")
                    st.caption(f"**{step.get('description', '')}**")
                else:
                    # Paso futuro
                    st.markdown(f"⚪ {step['label']}")
                    st.caption(step.get('description', ''))
        
        st.markdown("---")
    
    @staticmethod
    def send_notification(title: str, message: str, type: str = "info"):
        """Envía notificación al usuario"""
        if type == "success":
            st.success(f"✅ {title}: {message}")
        elif type == "error":
            st.error(f"❌ {title}: {message}")
        elif type == "warning":
            st.warning(f"⚠️ {title}: {message}")
        else:
            st.info(f"ℹ️ {title}: {message}")
    
    @staticmethod
    def export_to_csv(data: List[Dict], filename: str = "export.csv"):
        """Exporta datos a CSV"""
        if not data:
            st.warning("No hay datos para exportar")
            return
        
        df = pd.DataFrame(data)
        csv = df.to_csv(index=False)
        
        st.download_button(
            label="📥 Descargar CSV",
            data=csv,
            file_name=filename,
            mime="text/csv"
        )
    
    @staticmethod
    def export_to_excel(data: List[Dict], filename: str = "export.xlsx"):
        """Exporta datos a Excel"""
        if not data:
            st.warning("No hay datos para exportar")
            return
        
        df = pd.DataFrame(data)
        
        # Usar BytesIO para crear archivo en memoria
        from io import BytesIO
        output = BytesIO()
        
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Datos')
        
        output.seek(0)
        
        st.download_button(
            label="📊 Descargar Excel",
            data=output,
            file_name=filename,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    
    @staticmethod
    def create_dashboard_metrics(metrics: List[Dict]):
        """Crea panel de métricas"""
        cols = st.columns(len(metrics))
        
        for i, metric in enumerate(metrics):
            with cols[i]:
                delta = None
                if "delta" in metric:
                    delta = f"{metric['delta']}%"
                    color = "inverse" if metric.get('delta', 0) < 0 else "normal"
                else:
                    color = "off"
                
                st.metric(
                    label=metric.get("label", ""),
                    value=metric.get("value", 0),
                    delta=delta,
                    delta_color=color
                )
                
                if "description" in metric:
                    st.caption(metric["description"])
    
    @staticmethod
    def filter_dataframe(df: pd.DataFrame, filter_columns: List[str] = None) -> pd.DataFrame:
        """Agrega filtros interactivos a DataFrame"""
        if filter_columns is None:
            filter_columns = df.columns.tolist()
        
        # Crear filtros en sidebar
        filters = {}
        
        for col in filter_columns:
            if col in df.columns:
                if df[col].dtype == 'object':
                    # Filtro para columnas categóricas
                    unique_vals = df[col].dropna().unique().tolist()
                    if len(unique_vals) <= 20:  # Solo si hay pocos valores únicos
                        selected = st.sidebar.multiselect(
                            f"Filtrar por {col}",
                            options=unique_vals,
                            default=[]
                        )
                        if selected:
                            filters[col] = selected
        
        # Aplicar filtros
        filtered_df = df.copy()
        for col, values in filters.items():
            filtered_df = filtered_df[filtered_df[col].isin(values)]
        
        return filtered_df
    
    @staticmethod
    def generate_patient_summary(patient_data: Dict) -> str:
        """Genera resumen textual del paciente"""
        if not patient_data:
            return "No hay información del paciente"
        
        nombre = f"{patient_data.get('nombre', '')} {patient_data.get('apellido', '')}"
        dni = patient_data.get('dni', 'N/A')
        edad = Helpers.calculate_age(patient_data.get('fecha_nacimiento'))
        sexo = patient_data.get('sexo', 'N/A')
        empresa = patient_data.get('empresa_nombre', 'No registrada')
        
        summary = f"""
        **Paciente:** {nombre}
        **DNI:** {dni}
        **Edad:** {edad if edad else 'N/A'} años
        **Sexo:** {'Masculino' if sexo == 'M' else 'Femenino' if sexo == 'F' else 'N/A'}
        **Empresa:** {empresa}
        """
        
        return summary
    
    @staticmethod
    def check_permissions(required_permissions: List[str], user_role: str) -> bool:
        """Verifica permisos basados en rol"""
        # Mapeo de roles a permisos (simplificado)
        role_permissions = {
            'Administrador del Sistema': ['all'],
            'Médico Ocupacional': [
                'view_patients', 'edit_patients', 'view_clinical_history',
                'edit_clinical_history', 'create_fitness_concept'
            ],
            'Personal de Admisiones': [
                'view_patients', 'create_patients', 'create_admissions',
                'view_billing', 'register_payments'
            ],
            'Personal de Laboratorio': [
                'view_lab_samples', 'register_lab_results', 'update_logistics'
            ],
            'Tesorería': ['view_billing', 'register_payments', 'view_reports'],
            'Inventario': ['view_inventory', 'edit_inventory']
        }
        
        user_perms = role_permissions.get(user_role, [])
        
        if 'all' in user_perms:
            return True
        
        for perm in required_permissions:
            if perm in user_perms:
                return True
        
        return False

# Instancia global
helpers = Helpers()