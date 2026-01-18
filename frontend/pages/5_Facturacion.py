# frontend/pages/5_Facturacion.py
import streamlit as st
import requests
from datetime import datetime, timedelta
import os

st.set_page_config(page_title="Facturación", layout="wide")

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")

def _get_user_data() -> dict:
    user = st.session_state.get("user")
    return user if isinstance(user, dict) else {}

def _get_role_name(user_data: dict) -> str:
    rol = user_data.get("rol")
    if isinstance(rol, dict):
        return rol.get("nombre") or ""
    return user_data.get("rol_nombre") or user_data.get("role") or ""

def _auth_headers() -> dict:
    token = st.session_state.get("access_token") or ""
    return {"Authorization": f"Bearer {token}"} if token else {}

user_data = _get_user_data()
user_role = _get_role_name(user_data)
headers = _auth_headers()

st.title("💳 Módulo de Facturación")

if not st.session_state.get("access_token"):
    st.warning("Debes iniciar sesión para acceder a este módulo.")
    st.stop()

if user_role and user_role not in ["Personal de Admisiones", "Administrador del Sistema"]:
    st.error("❌ Solo Admisiones o Administrador puede acceder a esta página")
    st.stop()

with st.sidebar:
    st.markdown("### 👤 Sesión")
    st.write(f"Usuario: **{user_data.get('username', '')}**")
    st.write(f"Rol: **{user_role or '—'}**")

st.subheader("🧾 Crear Boleta / Factura")

col1, col2 = st.columns(2)

with col1:
    admision_id = st.number_input("Admisión ID *", min_value=1, step=1, value=1)
    tipo = st.selectbox("Tipo de comprobante", ["BOLETA", "FACTURA"])
    serie_default = "B001" if tipo == "BOLETA" else "F001"
    serie = st.text_input("Serie", value=serie_default)
    numero = st.number_input("Número correlativo", min_value=1, step=1, value=1)

with col2:
    fecha_emision = st.date_input("Fecha emisión", value=datetime.today())
    fecha_vencimiento = st.date_input("Fecha vencimiento", value=(datetime.today() + timedelta(days=15)))
    total = st.number_input("Total (incluye IGV)", min_value=0.0, step=1.0, value=0.0)
    estado = st.selectbox("Estado", ["Pendiente", "Pagada", "Vencida", "Anulada"], index=0)

#detalle = st.text_area("Detalle / Observaciones", placeholder="Descripción del servicio, etc.")
empresa_id = st.number_input("Empresa ID (opcional)", min_value=0, step=1, value=0)

# IGV 18% por defecto
IGV_RATE = 0.18
subtotal = round(total / (1 + IGV_RATE), 2) if total > 0 else 0.0
igv = round(total - subtotal, 2) if total > 0 else 0.0

st.caption(f"Subtotal: {subtotal} | IGV: {igv} | Total: {total}")

if st.button("✅ Registrar comprobante", use_container_width=True):
    numero_factura = f"{serie}-{int(numero):06d}"
    payload = {
        "admision_id": int(admision_id),
        "tipo_comprobante": tipo,
        "numero_factura": numero_factura,
        "fecha_emision": fecha_emision.isoformat(),
        "fecha_vencimiento": fecha_vencimiento.isoformat() if fecha_vencimiento else None,
        "subtotal": float(subtotal),
        "igv": float(igv),
        "total": float(total),
        "estado": estado,
        "empresa_id": int(empresa_id) if empresa_id else None,
        #"detalle": detalle
    }

    try:
        r = requests.post(f"{API_BASE_URL}/billing/invoices", json=payload, headers=headers, timeout=20)
        if r.status_code in (200, 201):
            st.success("✅ Comprobante registrado")
            st.json(r.json())
        else:
            st.error(f"❌ Error registrando ({r.request.url}): {r.status_code} - {r.text}")
    except Exception as e:
        st.error(f"⚠️ Error de conexión: {e}")

st.divider()
st.subheader("📄 Listado de comprobantes")

if st.button("🔄 Cargar comprobantes", use_container_width=True):
    try:
        r = requests.get(f"{API_BASE_URL}/billing/invoices", headers=headers, timeout=20)
        if r.status_code == 200:
            st.session_state["_billing_invoices"] = r.json()
        else:
            st.error(f"❌ Error listando: {r.status_code} - {r.text}")
    except Exception as e:
        st.error(f"⚠️ Error de conexión: {e}")

invoices = st.session_state.get("_billing_invoices", [])
if invoices:
    st.dataframe(invoices, use_container_width=True)
else:
    st.info("Pulsa 'Cargar comprobantes' para ver el listado.")
