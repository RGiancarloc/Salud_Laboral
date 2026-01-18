
"""
Componentes de autenticación para Streamlit
"""
import streamlit as st
import requests
from typing import Optional, Dict
from datetime import datetime, timedelta
import jwt
import os

class Authentication:
    """Manejador de autenticación para la aplicación"""
    
    def __init__(self, api_url: str = None):
        self.api_url = api_url or os.getenv("API_URL", "http://localhost:8000")
        self.token_key = "auth_token"
        self.user_key = "current_user"
        self.role_key = "user_role"
    
    def login_form(self) -> bool:
        """Renderiza formulario de login y maneja autenticación"""
        with st.form("login_form"):
            st.subheader("🔐 Iniciar Sesión")
            
            username = st.text_input("Usuario")
            password = st.text_input("Contraseña", type="password")
            
            submit_button = st.form_submit_button("Ingresar")
            
            if submit_button and username and password:
                return self.authenticate(username, password)
        
        return False
    
    def authenticate(self, username: str, password: str) -> bool:
        """Autentica usuario con la API"""
        try:
            response = requests.post(
                f"{self.api_url}/auth/token",
                data={"username": username, "password": password}
            )
            
            if response.status_code == 200:
                token_data = response.json()
                st.session_state[self.token_key] = token_data.get("access_token")
                st.session_state[self.user_key] = username
                st.session_state[self.role_key] = self._get_user_role(token_data.get("access_token"))
                st.success("✅ Autenticación exitosa")
                st.rerun()
                return True
            else:
                st.error("❌ Usuario o contraseña incorrectos")
                return False
                
        except Exception as e:
            st.error(f"⚠️ Error de conexión: {str(e)}")
            return False
    
    def _get_user_role(self, token: str) -> str:
        """Extrae el rol del usuario del token JWT"""
        try:
            payload = jwt.decode(token, options={"verify_signature": False})
            return payload.get("role", "usuario")
        except:
            return "usuario"
    
    def logout(self):
        """Cierra sesión del usuario"""
        for key in [self.token_key, self.user_key, self.role_key]:
            if key in st.session_state:
                del st.session_state[key]
        st.success("👋 Sesión cerrada correctamente")
        st.rerun()
    
    def is_authenticated(self) -> bool:
        """Verifica si el usuario está autenticado"""
        return self.token_key in st.session_state
    
    def get_token(self) -> Optional[str]:
        """Obtiene token de autenticación"""
        return st.session_state.get(self.token_key)
    
    def get_current_user(self) -> Optional[str]:
        """Obtiene usuario actual"""
        return st.session_state.get(self.user_key)
    
    def get_user_role(self) -> str:
        """Obtiene rol del usuario actual"""
        return st.session_state.get(self.role_key, "usuario")
    
    def require_auth(self):
        """Middleware que requiere autenticación"""
        if not self.is_authenticated():
            st.warning("🔒 Acceso no autorizado. Por favor inicie sesión.")
            if self.login_form():
                st.rerun()
            else:
                st.stop()
    
    def require_role(self, required_roles: list):
        """Middleware que requiere roles específicos"""
        self.require_auth()
        
        current_role = self.get_user_role()
        if current_role not in required_roles:
            st.error(f"🚫 Acceso denegado. Rol requerido: {', '.join(required_roles)}")
            st.stop()

def login_sidebar():
    """Muestra componente de login en sidebar"""
    auth = Authentication()
    
    if auth.is_authenticated():
        st.sidebar.markdown("---")
        st.sidebar.markdown(f"### 👤 {auth.get_current_user()}")
        st.sidebar.markdown(f"**Rol:** {auth.get_user_role()}")
        
        if st.sidebar.button("🚪 Cerrar Sesión"):
            auth.logout()
    else:
        with st.sidebar:
            if auth.login_form():
                st.rerun()

# Instancia global de autenticación
auth_manager = Authentication()