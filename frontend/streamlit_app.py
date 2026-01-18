import streamlit as st
import requests
from datetime import datetime
import pandas as pd
import os

# Configuración de página
st.set_page_config(
    page_title="Sistema de Salud Laboral",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E3A8A;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #3B82F6;
        margin-bottom: 1rem;
    }
    .card {
        background-color: #F3F4F6;
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        border-left: 5px solid #3B82F6;
    }
    .success-card { border-left: 5px solid #10B981; }
    .warning-card { border-left: 5px solid #F59E0B; }
    .error-card   { border-left: 5px solid #EF4444; }
</style>
""", unsafe_allow_html=True)

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")


# =========================
# Helpers (SAFE)
# =========================
def _get_token() -> str:
    return st.session_state.get("access_token") or ""

def _auth_headers() -> dict:
    tok = _get_token()
    return {"Authorization": f"Bearer {tok}"} if tok else {}

def _get_user() -> dict:
    u = st.session_state.get("user")
    return u if isinstance(u, dict) else {}

def _get_role_name(user: dict) -> str:
    """
    Soporta múltiples formatos:
    - user["rol"] = {"nombre": "..."}
    - user["rol_nombre"] = "..."
    - user["role"] = "..."
    - user["rol"] = "..."
    """
    rol = user.get("rol")
    if isinstance(rol, dict):
        return (rol.get("nombre") or "").strip()
    if isinstance(rol, str):
        return rol.strip()
    return str(user.get("rol_nombre") or user.get("role") or "").strip()


def check_authentication() -> bool:
    """Verificar si el usuario está autenticado"""
    if "access_token" not in st.session_state:
        st.session_state.access_token = None
    if "user" not in st.session_state:
        st.session_state.user = None
    return st.session_state.access_token is not None


def login():
    """Página de login"""
    st.markdown("<h1 class='main-header'>🔐 Inicio de Sesión</h1>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.form("login_form"):
            username = st.text_input("Usuario")
            password = st.text_input("Contraseña", type="password")
            submit = st.form_submit_button("Iniciar Sesión")

            if submit:
                if not username or not password:
                    st.warning("Por favor complete todos los campos")
                    return

                try:
                    response = requests.post(
                        f"{API_BASE_URL}/auth/token",
                        data={"username": username, "password": password},
                        timeout=20
                    )

                    if response.status_code == 200:
                        token_data = response.json()
                        st.session_state.access_token = token_data.get("access_token")

                        # Obtener información del usuario
                        headers = _auth_headers()
                        user_response = requests.get(
                            f"{API_BASE_URL}/auth/me",
                            headers=headers,
                            timeout=20
                        )

                        if user_response.status_code == 200:
                            st.session_state.user = user_response.json()
                            st.success("¡Inicio de sesión exitoso!")
                            st.rerun()
                        else:
                            st.session_state.access_token = None
                            st.error(f"Error al obtener información del usuario: {user_response.status_code} - {user_response.text}")
                    else:
                        st.error(f"Usuario o contraseña incorrectos ({response.status_code})")
                except Exception as e:
                    st.error(f"Error de conexión: {str(e)}")


def logout():
    """Cerrar sesión"""
    st.session_state.access_token = None
    st.session_state.user = None
    st.success("Sesión cerrada exitosamente")
    st.rerun()


def main_page():
    """Página principal"""
    user = _get_user()
    rol_nombre = _get_role_name(user)

    # Sidebar
    with st.sidebar:
        st.image("https://cdn-icons-png.flaticon.com/512/3067/3067256.png", width=100)

        nombre = user.get("nombre") or user.get("name") or user.get("username") or "Usuario"
        apellido = user.get("apellido") or ""
        st.markdown(f"### 👤 {nombre} {apellido}".strip())

        st.markdown(f"**Rol:** {rol_nombre or '—'}")
        st.markdown("---")

        # Navegación basada en rol (SAFE)
        menu_options = ["🏠 Dashboard"]

        if rol_nombre in ["Personal de Admisiones", "Administrador del Sistema"]:
            menu_options.extend(["📋 Admisiones", "💳 Facturación"])

        if rol_nombre in ["Médico Ocupacional", "Especialista", "Administrador del Sistema"]:
            menu_options.extend(["📋 Historia Clínica", "📄 Concepto de Aptitud"])

        if rol_nombre in ["Personal de Laboratorio", "Administrador del Sistema"]:
            menu_options.extend(["🔬 Laboratorio"])

        if rol_nombre in ["Administrador del Sistema"]:
            menu_options.extend(["⚙️ Administración", "📦 Inventario", "🚚 Logística"])

        menu_options.append("🚪 Cerrar Sesión")

        selected = st.selectbox("Navegación", menu_options)

        if selected == "🚪 Cerrar Sesión":
            logout()
            return

        st.markdown("---")
        st.markdown("### 📊 Estadísticas Rápidas")

        # Estadísticas (si fallan endpoints, no rompen la app)
        try:
            headers = _auth_headers()

            admissions_response = requests.get(
                f"{API_BASE_URL}/admissions",
                headers=headers,
                params={"estado": "Pendiente"},
                timeout=20
            )
            if admissions_response.status_code == 200:
                st.metric("Admisiones Pendientes", len(admissions_response.json()))

            lab_response = requests.get(
                f"{API_BASE_URL}/laboratory/samples",
                headers=headers,
                params={"estado": "Recibida"},
                timeout=20
            )
            if lab_response.status_code == 200:
                st.metric("Muestras Pendientes", len(lab_response.json()))

        except Exception as e:
            st.warning(f"No pude cargar estadísticas: {e}")

    # Navegación principal
    if selected == "🏠 Dashboard":
        show_dashboard()
    elif selected == "📋 Admisiones":
        st.switch_page("pages/1_Admisiones.py")
    elif selected == "📋 Historia Clínica":
        st.switch_page("pages/2_Historia_Clinica.py")
    elif selected == "🔬 Laboratorio":
        st.switch_page("pages/3_Laboratorio.py")
    elif selected == "📄 Concepto de Aptitud":
        st.switch_page("pages/4_Concepto_Aptitud.py")
    elif selected == "💳 Facturación":
        st.switch_page("pages/5_Facturacion.py")
    elif selected == "📦 Inventario":
        st.switch_page("pages/6_Inventario.py")
    elif selected == "⚙️ Administración":
        st.switch_page("pages/7_Administracion.py")
    elif selected == "🚚 Logística":
        show_logistics()


def show_dashboard():
    user = _get_user()
    st.markdown("<h1 class='main-header'>🏥 Sistema Inteligente de Salud Laboral</h1>", unsafe_allow_html=True)

    nombre = user.get("nombre") or user.get("name") or user.get("username") or "Usuario"
    apellido = user.get("apellido") or ""
    st.markdown(f"### 👋 Bienvenido(a), {nombre} {apellido}".strip())

    col1, col2, col3, col4 = st.columns(4)

    try:
        headers = _auth_headers()

        with col1:
            r = requests.get(f"{API_BASE_URL}/patients", headers=headers, timeout=20)
            if r.status_code == 200:
                st.metric("👥 Pacientes", len(r.json()))

        with col2:
            today = datetime.now().strftime("%Y-%m-%d")
            r = requests.get(f"{API_BASE_URL}/admissions", headers=headers, timeout=20)
            if r.status_code == 200:
                admissions_today = len([a for a in r.json() if str(a.get("fecha_admision", ""))[:10] == today])
                st.metric("📅 Admisiones Hoy", admissions_today)

        with col3:
            r = requests.get(f"{API_BASE_URL}/laboratory/samples", headers=headers, params={"estado": "Recibida"}, timeout=20)
            if r.status_code == 200:
                st.metric("🔬 Pendientes Lab", len(r.json()))

        with col4:
            r = requests.get(f"{API_BASE_URL}/billing/invoices", headers=headers, params={"estado": "Pendiente"}, timeout=20)
            if r.status_code == 200:
                st.metric("💳 Facturas Pendientes", len(r.json()))

    except Exception as e:
        st.warning(f"No pude cargar estadísticas del dashboard: {e}")

    st.markdown("---")
    st.markdown("<h3 class='sub-header'>⚡ Acciones Rápidas</h3>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("📋 Nueva Admisión", use_container_width=True):
            st.switch_page("pages/1_Admisiones.py")
    with c2:
        if st.button("🔍 Buscar Paciente", use_container_width=True):
            st.switch_page("pages/2_Historia_Clinica.py")
    with c3:
        if st.button("📊 Reportes", use_container_width=True):
            st.switch_page("pages/5_Facturacion.py")

    st.markdown("---")
    st.markdown("<h3 class='sub-header'>📋 Últimas Admisiones</h3>", unsafe_allow_html=True)

    try:
        headers = _auth_headers()
        r = requests.get(f"{API_BASE_URL}/admissions", headers=headers, params={"limit": 5}, timeout=20)
        if r.status_code == 200:
            admissions = r.json()
            if admissions:
                df = pd.DataFrame(admissions)
                cols = [c for c in ['id', 'paciente_id', 'fecha_admision', 'motivo', 'estado'] if c in df.columns]
                st.dataframe(df[cols], use_container_width=True)
            else:
                st.info("No hay admisiones recientes")
        else:
            st.warning(f"No pude cargar admisiones: {r.status_code} - {r.text}")
    except Exception as e:
        st.warning(f"Error: {e}")


def show_logistics():
    st.markdown("<h1 class='main-header'>🚚 Logística de Servicios</h1>", unsafe_allow_html=True)

    try:
        headers = _auth_headers()
        admission_id = st.number_input("Buscar por Número de Admisión", min_value=1)

        if admission_id:
            r = requests.get(f"{API_BASE_URL}/logistics/admission/{admission_id}", headers=headers, timeout=20)

            if r.status_code == 200:
                data = r.json()
                st.markdown(f"### Admisión #{admission_id}")
                st.markdown(f"**Paciente:** {data.get('patient_name', '')}")
                st.markdown(f"**Empresa:** {data.get('company', '')}")

                df = pd.DataFrame(data.get("logistics", []))
                st.dataframe(df, use_container_width=True)
            else:
                st.error(f"Admisión no encontrada: {r.status_code} - {r.text}")
    except Exception as e:
        st.error(f"Error: {e}")


def main():
    if check_authentication():
        main_page()
    else:
        login()


if __name__ == "__main__":
    main()
