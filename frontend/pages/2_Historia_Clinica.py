import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import os
from components.patient_search import PatientSearch

st.set_page_config(page_title="Historia Clínica", layout="wide")

# =========================
# Helpers
# =========================
def _get_api_base_url() -> str:
    return os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")

def _get_token() -> str:
    return st.session_state.get("access_token") or ""

def _auth_headers() -> dict:
    token = _get_token()
    return {"Authorization": f"Bearer {token}"} if token else {}

def _require_login():
    if not _get_token():
        st.warning("Debes iniciar sesión.")
        st.switch_page("streamlit_app.py")

# =========================
# Start
# =========================
_require_login()

st.markdown("<h1 class='main-header'>📋 Historia Clínica Ocupacional</h1>", unsafe_allow_html=True)

API_BASE_URL = _get_api_base_url()
headers = _auth_headers()

# =========================
# Buscar paciente
# =========================
st.markdown("### 🔍 Buscar Paciente")
search = PatientSearch()
patient_data, _ = search.search_component()

# Persistir selección de paciente (para que no se pierda con st.rerun)
if isinstance(patient_data, dict) and patient_data.get("id"):
    st.session_state["selected_patient"] = patient_data

selected_patient = st.session_state.get("selected_patient")

if isinstance(selected_patient, dict) and selected_patient.get("id"):
    patient_id = selected_patient["id"]  # ✅ ahora sí existe
    st.markdown(f"### 📄 Historial de {selected_patient.get('nombre','')} {selected_patient.get('apellido','')}")

    # Tabs para diferentes vistas
    tab1, tab2, tab3 = st.tabs(["Historial Completo", "Nueva Entrada", "Exámenes"])

    # =========================================================================
    # TAB 1 - HISTORIAL COMPLETO
    # =========================================================================
    with tab1:
        try:
            # ✅ FIX: usar patient_id definido arriba
            response = requests.get(
                f"{API_BASE_URL}/clinical-history/patient/{patient_id}",
                headers=headers,
                timeout=20
            )

            if response.status_code == 200:
                history = response.json()
                if history:
                    df = pd.DataFrame(history)

                    # Opcional: formatear fechas
                    if "fecha_consulta" in df.columns:
                        df["fecha_consulta"] = pd.to_datetime(
                            df["fecha_consulta"], errors="coerce"
                        ).dt.strftime("%Y-%m-%d %H:%M")

                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("No hay historial clínico registrado para este paciente.")
            else:
                st.error(f"Error al obtener historial: {response.status_code} - {response.text}")

        except Exception as e:
            st.error(f"Error de conexión: {str(e)}")

    # =========================================================================
    # TAB 2 - NUEVA ENTRADA
    # =========================================================================
    with tab2:
        st.markdown("### 🆕 Nueva Entrada de Historia Clínica")

        with st.form("clinical_history_form"):
            col1, col2 = st.columns(2)

            with col1:
                fecha_consulta = st.date_input("Fecha de Consulta", datetime.now())
                motivo = st.text_input(
                    "Motivo de Consulta",
                    placeholder="Ej: Control periódico, evaluación post-accidente, etc."
                )

            with col2:
                medico = st.text_input(
                    "Médico Evaluador",
                    value=st.session_state.get("current_user_name", "")
                )
                servicio = st.text_input(
                    "Servicio / Unidad",
                    placeholder="Ej: Medicina Ocupacional"
                )

            st.markdown("### 📝 Antecedentes y Evaluación")

            col1, col2 = st.columns(2)
            with col1:
                antecedentes_personales = st.text_area("Antecedentes Personales", height=150)
                antecedentes_familiares = st.text_area("Antecedentes Familiares", height=150)

            with col2:
                antecedentes_laborales = st.text_area("Antecedentes Laborales", height=150)
                examen_fisico = st.text_area("Examen Físico", height=150)

            diagnostico = st.text_area("Diagnóstico", height=100)
            tratamiento = st.text_area("Tratamiento/Recomendaciones", height=100)
            observaciones = st.text_area("Observaciones Adicionales", height=100)

            # Subir archivos
            st.markdown("### 📎 Adjuntar Documentos")
            uploaded_file = st.file_uploader(
                "Informe Médico",
                type=["pdf", "jpg", "jpeg", "png", "doc", "docx"],
                key="clinical_history_file",
            )

            submit = st.form_submit_button("💾 Guardar Entrada", type="primary")

        # ✅ Importante: manejar submit fuera del with del form (más claro)
        if submit:
            if not motivo:
                st.error("Por favor ingrese el motivo de consulta")
                st.stop()

            history_data = {
                "paciente_id": patient_id,  # ✅ usar el patient_id persistido
                "motivo_consulta": motivo,
                "fecha_consulta": fecha_consulta.isoformat(),  # útil si tu API lo acepta
                "medico": medico,
                "servicio": servicio,
                "antecedentes_personales": antecedentes_personales,
                "antecedentes_familiares": antecedentes_familiares,
                "antecedentes_laborales": antecedentes_laborales,
                "examen_fisico": examen_fisico,
                "diagnostico": diagnostico,
                "tratamiento": tratamiento,
                "observaciones": observaciones,
            }

            try:
                response = requests.post(
                    f"{API_BASE_URL}/clinical-history",
                    headers=headers,
                    json=history_data,
                    timeout=25
                )

                if response.status_code in (200, 201):
                    st.success("Historia clínica guardada correctamente")
                    history_entry = response.json() if response.text else {}

                    # Si se subió archivo, enviarlo a la API
                    if uploaded_file is not None and isinstance(history_entry, dict) and history_entry.get("id"):
                        files = {
                            "file": (
                                uploaded_file.name,
                                uploaded_file.getvalue(),
                                uploaded_file.type,
                            )
                        }
                        upload_data = {"description": "Informe médico adjunto"}

                        upload_response = requests.post(
                            f"{API_BASE_URL}/clinical-history/{history_entry['id']}/attachment",
                            headers=headers,
                            files=files,
                            data=upload_data,
                            timeout=30
                        )

                        if upload_response.status_code in (200, 201):
                            st.success("Archivo adjunto guardado correctamente")
                        else:
                            st.warning(
                                "La historia se guardó, pero hubo un problema al subir el archivo adjunto.\n\n"
                                f"{upload_response.status_code} - {upload_response.text}"
                            )

                    # refrescar para que aparezca en "Historial Completo"
                    st.rerun()
                else:
                    st.error(f"Error al guardar: {response.status_code} - {response.text}")

            except Exception as e:
                st.error(f"Error: {str(e)}")

    # =========================================================================
    # TAB 3 - EXÁMENES
    # =========================================================================
    with tab3:
        st.markdown("### 🧪 Exámenes Asociados")

        try:
            response = requests.get(
                f"{API_BASE_URL}/patients/{patient_id}/admissions",
                headers=headers,
                timeout=20
            )

            if response.status_code == 200:
                admissions = response.json()
                if not admissions:
                    st.info("No hay admisiones registradas para este paciente.")
                else:
                    for admission in admissions:
                        st.markdown(
                            f"**Admisión #{admission.get('id')} - {admission.get('fecha_admision','')}**"
                        )
                        st.markdown("---")
            else:
                st.error(f"Error al obtener admisiones: {response.status_code} - {response.text}")

        except Exception as e:
            st.error(f"Error: {str(e)}")

    # Botón opcional para limpiar selección (útil al cambiar de paciente)
    st.markdown("---")
    if st.button("🧹 Limpiar paciente seleccionado", use_container_width=True):
        st.session_state.pop("selected_patient", None)
        st.rerun()

else:
    st.info("Busque y seleccione un paciente para ver o registrar su historia clínica.")
