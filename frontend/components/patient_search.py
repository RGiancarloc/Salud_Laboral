"""
Componente para búsqueda y registro de pacientes (con token de sesión)
"""
import streamlit as st
import requests
from typing import Dict, Optional, Tuple
from datetime import datetime


class PatientSearch:
    """Componente de búsqueda y selección de pacientes"""

    def __init__(self, api_url: str = None, token: str = None):
        # API base
        self.api_url = api_url or st.session_state.get("api_url") or "http://localhost:8000"

        # Token (prioridad: parámetro -> session_state.access_token -> session_state.token)
        self.token = token or st.session_state.get("access_token") or st.session_state.get("token") or ""

        # Headers
        self.headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

    def _refresh_headers(self):
        """Re-lee token por si cambió en session_state."""
        self.token = self.token or st.session_state.get("access_token") or st.session_state.get("token") or ""
        self.headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

    def search_by_dni(self, dni: str) -> Optional[Dict]:
        """Busca paciente por DNI usando el endpoint que te responde 200: GET /patients/{dni}"""
        try:
            self._refresh_headers()

            # Si no hay token, el backend normalmente devuelve 401
            if not self.headers:
                st.error("❌ No hay token de sesión. Inicia sesión nuevamente.")
                return None

            response = requests.get(
                f"{self.api_url}/patients/{dni}",
                headers=self.headers,
                timeout=20,
            )

            if response.status_code == 200:
                data = response.json()
                return data if isinstance(data, dict) else None

            if response.status_code == 404:
                st.info(f"ℹ️ Paciente con DNI {dni} no encontrado")
                return None

            if response.status_code in (401, 403):
                st.error("❌ No se pudieron validar las credenciales (401/403). Vuelve a iniciar sesión.")
                return None

            st.error(f"❌ Error al buscar paciente: {response.status_code} - {response.text}")
            return None

        except Exception as e:
            st.error(f"⚠️ Error de conexión: {str(e)}")
            return None

    def search_component(self) -> Tuple[Optional[Dict], bool]:
        """Componente de búsqueda con interfaz visual"""
        col1, col2, col3 = st.columns([3, 1, 1])

        with col1:
            dni = st.text_input(
                "🔍 Buscar por DNI",
                placeholder="Ingrese DNI (8 dígitos)",
                max_chars=8
            )

        with col2:
            search_clicked = st.button("Buscar", use_container_width=True)

        with col3:
            clear_clicked = st.button("Limpiar", use_container_width=True)

        patient_data = None
        is_new = False

        if search_clicked and dni:
            if len(dni) != 8 or not dni.isdigit():
                st.error("⚠️ DNI debe tener 8 dígitos numéricos")
                return None, False

            with st.spinner("Buscando paciente..."):
                patient_data = self.search_by_dni(dni)

                if not patient_data:
                    is_new = st.checkbox("👤 Paciente no encontrado. ¿Crear nuevo registro?")
                    if is_new:
                        patient_data = self._new_patient_form(dni)

        if clear_clicked:
            st.rerun()

        return patient_data, is_new

    def _new_patient_form(self, dni: str) -> Optional[Dict]:
        """Formulario para nuevo paciente"""
        with st.expander("📝 Registrar Nuevo Paciente", expanded=True):
            st.markdown(f"**DNI:** {dni}")

            col1, col2 = st.columns(2)
            with col1:
                nombre = st.text_input("Nombres*", key=f"nombre_{dni}")
                fecha_nacimiento = st.date_input(
                    "Fecha de Nacimiento*",
                    min_value=datetime(1900, 1, 1),
                    max_value=datetime.today()
                )
                sexo = st.selectbox("Sexo*", ["M", "F"])

            with col2:
                apellido = st.text_input("Apellidos*", key=f"apellido_{dni}")
                telefono = st.text_input("Teléfono", key=f"telefono_{dni}")
                email = st.text_input("Email", key=f"email_{dni}")

            direccion = st.text_area("Dirección", key=f"direccion_{dni}")

            if st.button("💾 Registrar Paciente", key=f"registrar_{dni}"):
                if not nombre or not apellido:
                    st.error("⚠️ Nombre y apellido son obligatorios")
                    return None

                self._refresh_headers()
                if not self.headers:
                    st.error("❌ No hay token de sesión. Inicia sesión nuevamente.")
                    return None

                patient_payload = {
                    "dni": dni,
                    "nombre": nombre,
                    "apellido": apellido,
                    "fecha_nacimiento": fecha_nacimiento.isoformat(),
                    "sexo": sexo,
                    "telefono": telefono,
                    "email": email,
                    "direccion": direccion
                }

                try:
                    response = requests.post(
                        f"{self.api_url}/patients/",
                        json=patient_payload,
                        headers=self.headers,
                        timeout=30
                    )

                    if response.status_code in (200, 201):
                        st.success("✅ Paciente registrado exitosamente")
                        data = response.json()
                        return data if isinstance(data, dict) else patient_payload

                    if response.status_code in (401, 403):
                        st.error("❌ No se pudieron validar las credenciales (401/403). Vuelve a iniciar sesión.")
                        return None

                    st.error(f"❌ Error: {response.status_code} - {response.text}")
                    return None

                except Exception as e:
                    st.error(f"⚠️ Error de conexión: {str(e)}")
                    return None

        return None


def patient_search_component(api_url: str = None, token: str = None) -> Optional[Dict]:
    """
    Función de conveniencia para ser usada desde las páginas de Streamlit.
    Devuelve: dict | None
    """
    search = PatientSearch(api_url=api_url, token=token)
    patient_data, _ = search.search_component()
    return patient_data
