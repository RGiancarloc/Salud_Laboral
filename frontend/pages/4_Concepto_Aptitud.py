import streamlit as st
import requests
from datetime import datetime
from components.patient_search import patient_search_component

st.set_page_config(page_title="Concepto de Aptitud", layout="wide")


def _get_api_base_url() -> str:
    try:
        val = st.secrets.get("API_BASE_URL")
        if val:
            return val.rstrip("/")
    except Exception:
        pass
    return (st.session_state.get("api_url") or "http://localhost:8000").rstrip("/")


def _get_user_data() -> dict:
    user = st.session_state.get("user")
    return user if isinstance(user, dict) else {}


def _get_role_name(user_data: dict) -> str:
    rol = user_data.get("rol")
    if isinstance(rol, dict):
        return rol.get("nombre") or ""
    return user_data.get("rol_nombre") or user_data.get("role") or ""


def _normalize_patient(result):
    if isinstance(result, tuple):
        result = result[0] if len(result) > 0 else None
    return result if isinstance(result, dict) else None


def _auth_headers() -> dict:
    token = st.session_state.get("access_token") or st.session_state.get("token") or ""
    return {"Authorization": f"Bearer {token}"} if token else {}


def _fetch_patient_admissions(api_base: str, headers: dict, paciente_id: int):
    """
    Trae admisiones del paciente. Probamos rutas comunes.
    Devuelve lista de admisiones (puede ser vacía).
    """
    candidates = [
        f"/patients/{paciente_id}/admissions",
        f"/patients/{paciente_id}/admissions/",
        f"/admissions?paciente_id={paciente_id}",
        f"/admissions/?paciente_id={paciente_id}",
        f"/admissions?patient_id={paciente_id}",
        f"/admissions/?patient_id={paciente_id}",
        f"/admissions?pacienteId={paciente_id}",
        f"/admissions/?pacienteId={paciente_id}",
    ]

    last_err = None
    for path in candidates:
        url = f"{api_base}{path}"
        try:
            r = requests.get(url, headers=headers, timeout=20)
            if r.status_code == 200:
                data = r.json()
                if isinstance(data, list):
                    return data, url, None
                # a veces viene {"items":[...]}
                if isinstance(data, dict) and isinstance(data.get("items"), list):
                    return data["items"], url, None
                last_err = f"{url} -> 200 pero formato inesperado: {type(data)}"
            else:
                last_err = f"{url} -> {r.status_code} - {r.text}"
        except Exception as e:
            last_err = f"{url} -> EXCEPTION: {e}"

    return [], None, last_err


# =========================
# Start
# =========================
API_BASE_URL = _get_api_base_url()
user_data = _get_user_data()
user_role = _get_role_name(user_data)

st.title("📄 Concepto de Aptitud")

if not user_data:
    st.warning("Debes iniciar sesión para acceder a este módulo.")
    st.stop()

if user_role and user_role not in ["Médico Ocupacional", "Administrador del Sistema"]:
    st.error("❌ Solo el Médico Ocupacional o Administrador puede acceder a esta página")
    st.stop()

with st.sidebar:
    st.markdown("### 👤 Sesión")
    st.write(f"Usuario: **{user_data.get('username', '')}**")
    st.write(f"Rol: **{user_role or '—'}**")

headers = _auth_headers()
if not headers:
    st.warning("No hay token en sesión. Inicia sesión nuevamente.")
    st.stop()

# --- Selección de paciente (persistente) ---
patient_raw = patient_search_component(API_BASE_URL)
patient = _normalize_patient(patient_raw)

if patient and patient.get("id"):
    st.session_state["selected_patient_concepto"] = patient

colA, colB = st.columns([1, 1])
with colA:
    if st.button("🧹 Limpiar paciente", use_container_width=True):
        st.session_state.pop("selected_patient_concepto", None)
        st.session_state.pop("selected_admission_id_concepto", None)
        st.rerun()

patient = st.session_state.get("selected_patient_concepto")

if not patient:
    st.info("Seleccione un paciente para generar el Concepto de Aptitud.")
    st.stop()

st.success(
    f"Paciente seleccionado: {patient.get('dni','')} - {patient.get('nombre','')} {patient.get('apellido','')}"
)

paciente_id = patient.get("id")
if not paciente_id:
    st.error("El paciente seleccionado no tiene 'id'.")
    st.stop()

# =========================
# 1) Elegir admisión (porque el backend exige admision_id)
# =========================
admissions, admissions_url, admissions_err = _fetch_patient_admissions(API_BASE_URL, headers, int(paciente_id))

st.subheader("📌 Selecciona la Admisión (obligatoria)")

if not admissions:
    st.error(
        "No pude cargar admisiones para este paciente. "
        "El backend exige 'admision_id' para generar el concepto.\n\n"
        f"Último intento: {admissions_err}"
    )
    st.stop()

# armar opciones
def _adm_label(a: dict) -> str:
    aid = a.get("id")
    fecha = a.get("fecha_admision") or a.get("fecha") or ""
    estado = a.get("estado") or ""
    motivo = a.get("motivo") or ""
    return f"#{aid} | {fecha} | {estado} | {motivo}".strip()

adm_map = {}
for a in admissions:
    if isinstance(a, dict) and a.get("id") is not None:
        adm_map[_adm_label(a)] = a["id"]

# default: última por id (si se puede)
default_id = st.session_state.get("selected_admission_id_concepto")
if default_id is None:
    try:
        default_id = max(adm_map.values())
    except Exception:
        default_id = list(adm_map.values())[0]

labels = list(adm_map.keys())
default_index = 0
for i, lab in enumerate(labels):
    if adm_map[lab] == default_id:
        default_index = i
        break

selected_label = st.selectbox("Admisión", labels, index=default_index)
selected_admission_id = adm_map[selected_label]
st.session_state["selected_admission_id_concepto"] = selected_admission_id

if admissions_url:
    st.caption(f"Admisiones cargadas desde: {admissions_url}")

# =========================
# 2) Formulario del concepto
# =========================
st.subheader("🧾 Datos del Concepto de Aptitud")

col1, col2 = st.columns(2)
with col1:
    fecha_emision = st.date_input("Fecha de emisión", value=datetime.today())
    # UI: aptitud -> API: concepto
    aptitud_ui = st.selectbox("Aptitud", ["APTO", "APTO CON RESTRICCIONES", "NO APTO"])
with col2:
    empresa = st.text_input("Empresa", value=patient.get("empresa_nombre", "") or "")
    observaciones = st.text_area("Observaciones")

# map UI -> API (tu modelo en backend usa: 'Apto', 'No Apto', 'Apto con Restricciones')
MAP_CONCEPTO = {
    "APTO": "Apto",
    "NO APTO": "No Apto",
    "APTO CON RESTRICCIONES": "Apto con Restricciones",
}

concepto_api = MAP_CONCEPTO.get(aptitud_ui, aptitud_ui)

# Endpoint fijo (por ahora): usa el mismo que tú estabas llamando.
# Si tu backend tiene otra ruta real, cámbiala aquí.
CONCEPTO_ENDPOINT = f"{API_BASE_URL}/fitness-concept"

if st.button("📄 Generar Concepto PDF", use_container_width=True):
    payload = {
        "admision_id": int(selected_admission_id),   # ✅ requerido por tu 422
        "medico_id": user_data.get("id"),            # suele ser útil; si el backend no lo usa, lo ignora
        "concepto": concepto_api,                    # ✅ requerido por tu 422
        "restricciones": None,
        "observaciones": observaciones,
        "fecha_emision": fecha_emision.isoformat(),
        "estado": "Emitido",
        "empresa_id": None,                          # si tu backend lo requiere, luego lo completamos
        # opcionalmente puedes mandar empresa en observaciones si tu schema no lo tiene:
        # "observaciones": f"{observaciones}\nEmpresa: {empresa}",
    }

    try:
        r = requests.post(CONCEPTO_ENDPOINT, json=payload, headers=headers, timeout=30)

        if r.status_code in (200, 201):
            data = r.json() if r.text else {}
            st.success("✅ Concepto generado")

            # si el backend devuelve URL del PDF:
            pdf_url = data.get("pdf_url") or data.get("url") or data.get("informe_pdf_url") or ""
            if pdf_url:
                st.markdown(f"🔗 PDF: {pdf_url}")
            else:
                st.json(data)
        else:
            st.error(f"❌ Error generando concepto: {r.status_code} - {r.text}")

    except Exception as e:
        st.error(f"⚠️ Error de conexión: {e}")
