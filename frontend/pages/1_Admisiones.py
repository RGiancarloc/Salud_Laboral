import streamlit as st
import requests
from datetime import datetime
import pandas as pd
import os
from components.patient_search import PatientSearch

st.set_page_config(page_title="Admisiones", layout="wide")

# =========================
# Helpers
# =========================
def _get_api_base_url() -> str:
    return os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")

def _get_token() -> str:
    # En tu streamlit_app.py usas access_token
    return st.session_state.get("access_token") or ""

def _auth_headers() -> dict:
    token = _get_token()
    return {"Authorization": f"Bearer {token}"} if token else {}

def _require_login():
    if not _get_token():
        st.warning("Debes iniciar sesión.")
        st.switch_page("streamlit_app.py")

def _fetch_exam_types(api_base: str, headers: dict):
    """
    Intenta varias rutas posibles. Devuelve (lista_examenes, url_que_funciono, ultimo_error)
    Espera lista de objetos con al menos: id, nombre, precio (si existe).
    """
    candidates = [
        "/exams",
        "/exams/",
        "/exam-types",
        "/exam-types/",
        "/tipos-examen",
        "/tipos-examen/",
        "/tipo-examen",
        "/tipo-examen/",
        "/tipo_examen",
        "/tipo_examen/",
        "/tipoexamen",
        "/tipoexamen/",
    ]

    last_err = None
    for path in candidates:
        url = f"{api_base}{path}"
        try:
            r = requests.get(url, headers=headers, timeout=15)
            if r.status_code == 200:
                data = r.json()
                # debe ser lista
                if isinstance(data, list):
                    return data, url, None
                last_err = f"{url} -> 200 pero no devolvió lista (tipo={type(data)})"
            else:
                last_err = f"{url} -> {r.status_code} - {r.text}"
        except Exception as e:
            last_err = f"{url} -> EXCEPTION: {e}"

    return [], None, last_err

# =========================
# Start
# =========================
_require_login()

st.markdown("<h1 class='main-header'>📋 Módulo de Admisiones</h1>", unsafe_allow_html=True)

API_BASE_URL = _get_api_base_url()
headers = _auth_headers()

tab1, tab2, tab3 = st.tabs(["Nueva Admisión", "Buscar Paciente", "Calendario de Turnos"])

# =============================================================================
# TAB 1 - NUEVA ADMISIÓN
# =============================================================================
with tab1:
    st.markdown("### 🆕 Registrar Nueva Admisión")

    # --- Buscar/Registrar paciente (componente) ---
    search = PatientSearch()
    patient_data, _ = search.search_component()

    # Persistir selección
    if isinstance(patient_data, dict) and patient_data.get("id"):
        st.session_state["selected_patient"] = patient_data

    selected_patient = st.session_state.get("selected_patient")

    if isinstance(selected_patient, dict) and selected_patient.get("id"):
        st.markdown(
            f"**Paciente seleccionado:** {selected_patient.get('nombre','')} {selected_patient.get('apellido','')}"
        )

        # --- cargar exámenes ---
        exam_types, exam_url, exam_err = _fetch_exam_types(API_BASE_URL, headers)

        if not exam_types:
            st.error(
                "No pude cargar exámenes. "
                "Esto significa que tu BACKEND no tiene un endpoint para listar exámenes/tipo_examen.\n\n"
                f"Último intento: {exam_err}\n\n"
                "Solución: entra a http://localhost:8000/docs y busca el endpoint real "
                "para 'exámenes' o 'tipo_examen'."
            )

        with st.form("admission_form"):
            col1, col2 = st.columns(2)

            with col1:
                admission_date = st.date_input("Fecha de Admisión", datetime.now())
                motivo = st.text_input("Motivo de la Admisión", placeholder="Ej: Examen pre-ingreso")

            with col2:
                exam_ids = []
                if exam_types:
                    # Armar opciones robustas (por si el backend usa otras keys)
                    exam_options = {}
                    for e in exam_types:
                        if not isinstance(e, dict):
                            continue
                        eid = e.get("id") or e.get("tipo_examen_id") or e.get("examen_id")
                        nombre = e.get("nombre") or e.get("descripcion") or e.get("tipo") or f"Examen {eid}"
                        precio = e.get("precio")
                        label = f"{nombre}" if precio is None else f"{nombre} - S/. {float(precio):.2f}"
                        if eid is not None:
                            exam_options[label] = eid

                    selected_exams = st.multiselect(
                        "Exámenes a Realizar",
                        options=list(exam_options.keys()),
                    )
                    exam_ids = [exam_options[x] for x in selected_exams]

                    if exam_url:
                        st.caption(f"Exámenes cargados desde: {exam_url}")

            st.markdown("### 📎 Documentos Adjuntos (solo UI, sin envío a la API)")
            st.file_uploader(
                "Subir documentos (opcional)",
                type=["pdf", "jpg", "jpeg", "png"],
                accept_multiple_files=True,
                key="admission_files",
            )

            submit = st.form_submit_button("Registrar Admisión", type="primary")

        if submit:
            if not motivo:
                st.error("Debe indicar el motivo.")
                st.stop()

            if not exam_ids:
                st.error("Debes seleccionar al menos 1 examen (y tu backend debe exponerlos).")
                st.stop()

            payload = {
                "paciente_id": selected_patient["id"],
                "fecha_admision": admission_date.isoformat(),
                "motivo": motivo,
                "examenes_ids": exam_ids,
            }

            try:
                r = requests.post(f"{API_BASE_URL}/admissions/", headers=headers, json=payload, timeout=20)
                if r.status_code in (200, 201):
                    st.success("✅ Admisión registrada correctamente")
                    # limpiar selección si quieres
                    # st.session_state.pop("selected_patient", None)
                    st.rerun()
                else:
                    st.error(f"Error al registrar admisión: {r.status_code} - {r.text}")
            except Exception as e:
                st.error(f"Error de conexión: {e}")

    else:
        st.info("Primero busque o registre un paciente para continuar.")
        # Si tu component a veces devuelve None, esto evita confusiones:
        if st.button("Limpiar selección", use_container_width=True):
            st.session_state.pop("selected_patient", None)
            st.rerun()

# =============================================================================
# TAB 2 - BUSCAR PACIENTE
# =============================================================================
with tab2:
    st.markdown("### 🔍 Buscar Pacientes")

    col1, col2 = st.columns(2)
    with col1:
        filtro_dni = st.text_input("Filtrar por DNI")
    with col2:
        filtro_nombre = st.text_input("Filtrar por Nombre o Apellido")

    try:
        params = {}
        if filtro_dni:
            params["dni"] = filtro_dni
        if filtro_nombre:
            params["nombre"] = filtro_nombre

        r = requests.get(f"{API_BASE_URL}/patients/", headers=headers, params=params or None, timeout=20)
        if r.status_code == 200:
            patients = r.json()
            if patients:
                df = pd.DataFrame(patients)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No se encontraron pacientes con esos filtros.")
        else:
            st.error(f"Error al cargar pacientes: {r.status_code} - {r.text}")
    except Exception as e:
        st.error(f"Error de conexión: {e}")

# =============================================================================
# TAB 3 - CALENDARIO DE TURNOS
# =============================================================================
with tab3:
    st.markdown("### 📅 Calendario de Turnos")

    try:
        r = requests.get(f"{API_BASE_URL}/admissions/", headers=headers, params={"limit": 200}, timeout=20)
        if r.status_code == 200:
            admissions = r.json()
            if admissions:
                df = pd.DataFrame(admissions)
                if "fecha_admision" in df.columns:
                    df["Fecha"] = pd.to_datetime(df["fecha_admision"], errors="coerce").dt.date
                else:
                    df["Fecha"] = datetime.today().date()

                st.markdown("#### 📊 Turnos por Fecha")
                date_group = df.groupby("Fecha").size().reset_index(name="Cantidad").sort_values("Fecha")
                st.bar_chart(date_group.set_index("Fecha"))

                st.markdown("#### 📝 Detalles de Turnos")
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No hay turnos programados")
        else:
            st.error(f"Error al cargar turnos: {r.status_code} - {r.text}")
    except Exception as e:
        st.error(f"Error: {e}")
