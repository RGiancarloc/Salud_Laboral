import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Administración", layout="wide")


def _get_api_base_url() -> str:
    """Lee API_BASE_URL sin fallar si no hay secrets.toml."""
    try:
        val = st.secrets.get("API_BASE_URL")
        if val:
            return val
    except Exception:
        pass
    return st.session_state.get("api_url") or "http://localhost:8000"


def _get_user_data() -> dict:
    user = st.session_state.get("user")
    return user if isinstance(user, dict) else {}


def _get_role_name(user_data: dict) -> str:
    rol = user_data.get("rol")
    if isinstance(rol, dict):
        return rol.get("nombre") or ""
    return user_data.get("rol_nombre") or user_data.get("role") or ""


API_BASE_URL = _get_api_base_url()
user_data = _get_user_data()
user_role = _get_role_name(user_data)

st.title("🛠️ Módulo de Administración")

if not user_data:
    st.warning("Debes iniciar sesión para acceder a este módulo.")
    st.stop()

if user_role and user_role != "Administrador del Sistema":
    st.error("❌ Solo el Administrador del Sistema puede acceder a esta página")
    st.stop()

with st.sidebar:
    st.markdown("### 👤 Sesión")
    st.write(f"Usuario: **{user_data.get('username', '')}**")
    st.write(f"Rol: **{user_role or '—'}**")

token = st.session_state.get("access_token") 
headers = {"Authorization": f"Bearer {token}"} if token else {}

# --- Usuarios ---
st.subheader("👥 Gestión de Usuarios")

col1, col2 = st.columns([2, 1])

with col1:
    if st.button("🔄 Cargar usuarios", use_container_width=True):
        try:
            r = requests.get(f"{API_BASE_URL}/admin/users", headers=headers, timeout=15)
            if r.status_code == 200:
                st.session_state["_admin_users"] = r.json()
            else:
                st.error(f"❌ Error cargando usuarios: {r.status_code} - {r.text}")
        except Exception as e:
            st.error(f"⚠️ Error de conexión: {e}")

    users = st.session_state.get("_admin_users", [])
    if users:
        st.dataframe(pd.DataFrame(users), use_container_width=True)
    else:
        st.info("Pulsa 'Cargar usuarios' para ver la lista.")

with col2:
    st.markdown("#### ➕ Crear usuario")
    username = st.text_input("Usuario")
    email = st.text_input("Email")
    password = st.text_input("Contraseña", type="password")
    nombre = st.text_input("Nombre")
    apellido = st.text_input("Apellido")
    dni = st.text_input("DNI")
    rol_id = st.number_input("ID Rol", min_value=1, step=1)

    if st.button("✅ Crear", use_container_width=True):
        payload = {
            "username": username,
            "email": email,
            "password": password,
            "nombre": nombre,
            "apellido": apellido,
            "dni": dni,
            "rol_id": int(rol_id),
        }
        try:
            r = requests.post(f"{API_BASE_URL}/admin/users", json=payload, headers=headers, timeout=15)
            if r.status_code in (200, 201):
                st.success("✅ Usuario creado")
                st.json(r.json())
                st.session_state.pop("_admin_users", None)  # forzar refresh
            else:
                st.error(f"❌ Error creando usuario: {r.status_code} - {r.text}")
        except Exception as e:
            st.error(f"⚠️ Error de conexión: {e}")

st.divider()

# --- Roles ---
st.subheader("🧩 Roles")

if st.button("🔄 Cargar roles", use_container_width=True):
    try:
        r = requests.get(f"{API_BASE_URL}/admin/roles", headers=headers, timeout=15)
        if r.status_code == 200:
            st.session_state["_admin_roles"] = r.json()
        else:
            st.error(f"❌ Error cargando roles: {r.status_code} - {r.text}")
    except Exception as e:
        st.error(f"⚠️ Error de conexión: {e}")

roles = st.session_state.get("_admin_roles", [])
if roles:
    st.dataframe(pd.DataFrame(roles), use_container_width=True)
else:
    st.info("Pulsa 'Cargar roles' para ver la lista.")
