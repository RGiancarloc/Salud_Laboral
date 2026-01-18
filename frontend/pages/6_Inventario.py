import streamlit as st
import requests
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Inventario", layout="wide")

# Verificar autenticación
if "access_token" not in st.session_state:
    st.switch_page("streamlit_app.py")

st.markdown("<h1 class='main-header'>📦 Módulo de Inventario y Logística</h1>", unsafe_allow_html=True)

API_BASE_URL = st.secrets.get("API_BASE_URL", "http://localhost:8000")
headers = {"Authorization": f"Bearer {st.session_state.access_token}"}

# Tabs principales
tab1, tab2, tab3 = st.tabs(["📋 Gestión de Inventario", "🔄 Movimientos", "⚠️ Alertas de Stock"])

with tab1:
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("### 📦 Productos en Inventario")
    
    with col2:
        if st.button("➕ Nuevo Producto"):
            st.session_state.show_new_product_form = True
    
    # Mostrar/ocultar formulario de nuevo producto
    if st.session_state.get("show_new_product_form", False):
        with st.form("new_product_form"):
            st.markdown("#### Nuevo Producto")
            
            col1, col2 = st.columns(2)
            
            with col1:
                codigo = st.text_input("Código del Producto*")
                nombre = st.text_input("Nombre del Producto*")
                categoria = st.text_input("Categoría")
                unidad_medida = st.selectbox("Unidad de Medida", ["Unidad", "Caja", "Paquete", "Litro", "Kg", "Otro"])
            
            with col2:
                stock_minimo = st.number_input("Stock Mínimo*", min_value=1, value=10)
                precio_unitario = st.number_input("Precio Unitario*", min_value=0.0, value=0.0, step=0.01)
                descripcion = st.text_area("Descripción")
            
            col1, col2 = st.columns(2)
            with col1:
                submit = st.form_submit_button("💾 Guardar Producto")
            with col2:
                cancel = st.form_submit_button("❌ Cancelar")
            
            if cancel:
                st.session_state.show_new_product_form = False
                st.rerun()
            
            if submit:
                if not codigo or not nombre:
                    st.error("Por favor complete los campos obligatorios (*)")
                else:
                    product_data = {
                        "codigo": codigo,
                        "nombre": nombre,
                        "descripcion": descripcion,
                        "unidad_medida": unidad_medida,
                        "stock_minimo": stock_minimo,
                        "precio_unitario": precio_unitario,
                        "categoria_id": 1  # Esto dependería de tu estructura de categorías
                    }
                    
                    try:
                        # En una implementación real, aquí enviarías los datos al backend
                        st.success(f"Producto '{nombre}' guardado exitosamente")
                        st.session_state.show_new_product_form = False
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
    
    # Lista de productos
    try:
        response = requests.get(
            f"{API_BASE_URL}/inventory/products",
            headers=headers
        )
        
        if response.status_code == 200:
            products = response.json()
            
            if products:
                # Preparar datos para la tabla
                product_data = []
                for product in products:
                    # Verificar stock bajo
                    stock_status = "✅ Suficiente"
                    if product.get("low_stock", False):
                        stock_status = "⚠️ Bajo"
                    elif product.get("stock_actual", 0) == 0:
                        stock_status = "❌ Agotado"
                    
                    product_data.append({
                        "ID": product["id"],
                        "Código": product["codigo"],
                        "Nombre": product["nombre"],
                        "Categoría": product.get("categoria_nombre", "General"),
                        "Stock Actual": product.get("stock_actual", 0),
                        "Stock Mínimo": product.get("stock_minimo", 10),
                        "Estado": stock_status,
                        "Precio": f"S/. {product.get('precio_unitario', 0):.2f}"
                    })
                
                df = pd.DataFrame(product_data)
                st.dataframe(df, use_container_width=True)
                
                # Estadísticas rápidas
                col1, col2, col3 = st.columns(3)
                
                total_products = len(products)
                low_stock_count = len([p for p in products if p.get("low_stock", False)])
                out_of_stock_count = len([p for p in products if p.get("stock_actual", 0) == 0])
                
                with col1:
                    st.metric("Total Productos", total_products)
                
                with col2:
                    st.metric("Stock Bajo", low_stock_count)
                
                with col3:
                    st.metric("Agotados", out_of_stock_count)
            else:
                st.info("No hay productos en inventario")
        else:
            st.error("Error al cargar productos")
    except Exception as e:
        st.error(f"Error: {str(e)}")

with tab2:
    st.markdown("### 🔄 Movimientos de Inventario")
    
    # Formulario para nuevo movimiento
    with st.expander("➕ Registrar Nuevo Movimiento", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            # Seleccionar producto
            try:
                products_response = requests.get(
                    f"{API_BASE_URL}/inventory/products",
                    headers=headers
                )
                
                if products_response.status_code == 200:
                    products = products_response.json()
                    product_options = {f"{p['codigo']} - {p['nombre']} (Stock: {p.get('stock_actual', 0)})": p['id'] for p in products}
                    selected_product = st.selectbox("Producto", list(product_options.keys()))
                    producto_id = product_options[selected_product] if selected_product else None
                    
                    # Mostrar stock actual
                    if selected_product:
                        selected_product_data = next(p for p in products if p['id'] == producto_id)
                        st.info(f"Stock actual: {selected_product_data.get('stock_actual', 0)} {selected_product_data.get('unidad_medida', 'unidades')}")
                else:
                    st.error("Error al cargar productos")
                    producto_id = None
            except:
                producto_id = None
        
        with col2:
            tipo_movimiento = st.radio(
                "Tipo de Movimiento",
                ["Entrada", "Salida"],
                horizontal=True
            )
            
            cantidad = st.number_input("Cantidad", min_value=1, value=1)
            motivo = st.text_area("Motivo/Descripción", height=100)
        
        if st.button("📝 Registrar Movimiento"):
            if not producto_id:
                st.error("Por favor seleccione un producto")
            elif not motivo:
                st.error("Por favor ingrese el motivo del movimiento")
            else:
                movement_data = {
                    "producto_id": producto_id,
                    "tipo_movimiento": tipo_movimiento,
                    "cantidad": cantidad,
                    "motivo": motivo
                }
                
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/inventory/movements",
                        headers=headers,
                        json=movement_data
                    )
                    
                    if response.status_code == 200:
                        st.success("✅ Movimiento registrado exitosamente")
                        st.rerun()
                    else:
                        st.error(f"Error: {response.text}")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    # Historial de movimientos
    st.markdown("#### 📋 Historial Reciente")
    
    try:
        # En una implementación real, aquí obtendrías los movimientos
        # Por ahora simulamos algunos datos
        movements_data = [
            {"Fecha": "2024-01-15", "Producto": "JERINGAS 10ML", "Tipo": "Entrada", "Cantidad": 100, "Usuario": "Admin"},
            {"Fecha": "2024-01-14", "Producto": "GUANTES L", "Tipo": "Salida", "Cantidad": 50, "Usuario": "Enfermera"},
            {"Fecha": "2024-01-13", "Producto": "ALGODÓN", "Tipo": "Entrada", "Cantidad": 200, "Usuario": "Admin"},
            {"Fecha": "2024-01-12", "Producto": "TUBOS DE ENSAYO", "Tipo": "Salida", "Cantidad": 30, "Usuario": "Laboratorio"},
            {"Fecha": "2024-01-11", "Producto": "AGUJAS 21G", "Tipo": "Entrada", "Cantidad": 500, "Usuario": "Admin"},
        ]
        
        df = pd.DataFrame(movements_data)
        st.dataframe(df, use_container_width=True)
        
        # Filtros
        col1, col2 = st.columns(2)
        
        with col1:
            start_date = st.date_input("Desde", datetime.now().replace(day=1))
        
        with col2:
            end_date = st.date_input("Hasta", datetime.now())
        
        if st.button("Filtrar"):
            st.info("Filtro aplicado (simulación)")
        
        # Exportar
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Exportar Historial",
            data=csv,
            file_name=f"movimientos_inventario_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    except Exception as e:
        st.error(f"Error: {str(e)}")

with tab3:
    st.markdown("### ⚠️ Alertas de Stock Bajo")
    
    try:
        response = requests.get(
            f"{API_BASE_URL}/inventory/products/low-stock",
            headers=headers
        )
        
        if response.status_code == 200:
            low_stock_products = response.json()
            
            if low_stock_products:
                st.warning(f"⚠️ Hay {len(low_stock_products)} productos con stock bajo o agotado")
                
                alert_data = []
                for product in low_stock_products:
                    stock_actual = product.get("stock_actual", 0)
                    stock_minimo = product.get("stock_minimo", 10)
                    
                    # Calcular urgencia
                    if stock_actual == 0:
                        nivel = "❌ AGOTADO"
                        color = "error-card"
                    elif stock_actual <= stock_minimo * 0.3:
                        nivel = "🔴 URGENTE"
                        color = "error-card"
                    elif stock_actual <= stock_minimo * 0.7:
                        nivel = "🟡 ALERTA"
                        color = "warning-card"
                    else:
                        nivel = "🟢 ATENCIÓN"
                        color = "warning-card"
                    
                    alert_data.append({
                        "Producto": f"{product['codigo']} - {product['nombre']}",
                        "Stock Actual": stock_actual,
                        "Stock Mínimo": stock_minimo,
                        "Diferencia": stock_actual - stock_minimo,
                        "Nivel": nivel
                    })
                
                df = pd.DataFrame(alert_data)
                st.dataframe(df, use_container_width=True)
                
                # Botón para generar orden de compra
                if st.button("📋 Generar Orden de Compra"):
                    st.success("✅ Orden de compra generada (simulación)")
                    
                    # En una implementación real, aquí crearías una orden de compra
                    # con todos los productos de bajo stock
            else:
                st.success("🎉 ¡No hay alertas de stock bajo!")
        else:
            st.error("Error al cargar alertas de stock")
    except Exception as e:
        st.error(f"Error: {str(e)}")
    
    # Logística de servicios
    st.markdown("---")
    st.markdown("### 🚚 Logística de Servicios")
    
    # Búsqueda rápida de estado
    admission_id = st.number_input("Buscar por Número de Admisión", min_value=1)
    
    if admission_id and st.button("Consultar Estado"):
        try:
            response = requests.get(
                f"{API_BASE_URL}/logistics/admission/{admission_id}",
                headers=headers
            )
            
            if response.status_code == 200:
                logistics_info = response.json()
                
                st.markdown(f"#### Admisión #{admission_id}")
                st.markdown(f"**Paciente:** {logistics_info['patient_name']}")
                st.markdown(f"**Empresa:** {logistics_info['company']}")
                
                # Mostrar estados
                for log in logistics_info['logistics']:
                    status_icon = {
                        'Pendiente': '⏳',
                        'Muestra Recibida': '📦',
                        'En Camino a Lab': '🚚',
                        'En Proceso en Lab': '🔬',
                        'Informe en Revisión': '📄',
                        'Completado': '✅',
                        'Cancelado': '❌'
                    }.get(log['status'], '❓')
                    
                    st.markdown(f"{status_icon} **{log['exam_type']}:** {log['status']}")
                    if log['location']:
                        st.markdown(f"   📍 {log['location']}")
                    if log['last_update']:
                        st.markdown(f"   🕒 Última actualización: {log['last_update']}")
            else:
                st.error("Admisión no encontrada")
        except Exception as e:
            st.error(f"Error: {str(e)}")