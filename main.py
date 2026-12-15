import os
import streamlit as st
import plotly.express as px
from consultas import obtener_metricas_dashboard

st.set_page_config(
    page_title="BI Autoservicio | AWS RDS",
    page_icon="🛒",
    layout="wide"
)

# Encabezado con indicador de entorno y botón de recarga
col_titulo, col_accion = st.columns([4, 1])
with col_titulo:
    st.title("🛒 Inteligencia de Datos — Tienda de Autoservicio")
    origen = "Amazon RDS (MySQL + SSL)" if "amazonaws.com" in os.getenv("DB_HOST", "") else "Entorno Local (SQLite)"
    st.caption(f"Origen de datos activo: **{origen}** | Arquitectura Desacoplada")

with col_accion:
    st.write("")
    if st.button("🔄 Actualizar datos", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

datos = obtener_metricas_dashboard()

if datos is None:
    st.error("❌ No se pudo establecer conexión con la base de datos. Revisa las variables en `.env` y reglas de red.")
    st.stop()

df_dept = datos["ventas_dept"]
df_tiempo = datos["ventas_tiempo"]
df_inv = datos["inventario_riesgo"]
df_rent = datos["rentabilidad"]
df_ped = datos["pedidos"]

if df_dept.empty or df_inv.empty:
    st.warning("⚠️ La base de datos está conectada, pero aún no contiene registros.")
    st.stop()

# KPIs Principales
ingresos_totales = float(df_dept["ingresos_totales"].sum())
unidades_totales = int(df_dept["unidades_vendidas"].sum())
productos_criticos = int((df_inv["stock"] <= df_inv["stock_min"]).sum())
margen_promedio = float(df_rent["margen_porcentaje"].mean())

col1, col2, col3, col4 = st.columns(4)
col1.metric("💰 Ingresos Totales", f"${ingresos_totales:,.2f}")
col2.metric("📦 Unidades Vendidas", f"{unidades_totales:,}")
col3.metric("🚨 Alertas de Stock Crítico", f"{productos_criticos} productos", delta="-Requiere reabasto", delta_color="inverse")
col4.metric("📈 Margen Bruto Promedio", f"{margen_promedio:.1f}%")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Ventas por Departamento",
    "⚠️ Control de Inventario y Reabasto",
    "💎 Rentabilidad y Proveedores",
    "🏗️ Arquitectura y Buenas Prácticas"
])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Ingresos por Departamento")
        fig_dept = px.bar(
            df_dept,
            x="departamento",
            y="ingresos_totales",
            color="departamento",
            text_auto=".2s",
            labels={"departamento": "Departamento", "ingresos_totales": "Ingresos ($)"}
        )
        st.plotly_chart(fig_dept, use_container_width=True)

    with c2:
        st.subheader("Tendencia Diaria de Ventas")
        fig_linea = px.line(
            df_tiempo,
            x="dia",
            y="ventas_dia",
            markers=True,
            labels={"dia": "Fecha", "ventas_dia": "Ventas ($)"}
        )
        st.plotly_chart(fig_linea, use_container_width=True)

    st.dataframe(df_dept, use_container_width=True, hide_index=True)

with tab2:
    st.subheader("Diagnóstico de Inventario y Detección de Desabasto")
    filtro_dept = st.multiselect(
        "Filtrar por departamento:",
        options=df_inv["departamento"].unique(),
        default=df_inv["departamento"].unique()
    )
    df_inv_filtrado = df_inv[df_inv["departamento"].isin(filtro_dept)]

    fig_inv = px.bar(
        df_inv_filtrado,
        x="nombre_producto",
        y=["stock", "stock_min"],
        barmode="group",
        labels={"value": "Unidades", "nombre_producto": "Producto", "variable": "Indicador"}
    )
    st.plotly_chart(fig_inv, use_container_width=True)

    st.dataframe(df_inv_filtrado, use_container_width=True, hide_index=True)

    csv_reorden = df_inv[df_inv["stock"] <= df_inv["stock_min"]].to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Descargar Orden Sugerida de Reabasto (CSV)",
        data=csv_reorden,
        file_name="orden_reabasto_critico.csv",
        mime="text/csv"
    )

with tab3:
    st.subheader("Análisis de Márgenes de Ganancia por Producto y Proveedor")
    fig_margen = px.scatter(
        df_rent,
        x="costo_compra",
        y="precio_venta",
        size="margen_porcentaje",
        color="departamento",
        hover_name="nombre_producto",
        labels={"costo_compra": "Costo de Compra ($)", "precio_venta": "Precio de Venta ($)"}
    )
    st.plotly_chart(fig_margen, use_container_width=True)

    st.dataframe(df_rent, use_container_width=True, hide_index=True)

    st.subheader("Estado de Pedidos a Proveedores")
    st.dataframe(df_ped, use_container_width=True, hide_index=True)

with tab4:
    st.subheader("Arquitectura y Buenas Prácticas Implementadas")
    st.markdown("""
    * **Separación de responsabilidades:** Arquitectura modular dividida en conexión (`conexion.py`), capa de datos (`consultas.py`) y presentación (`main.py`).
    * **Seguridad en tránsito y secretos:** Cifrado TLS/SSL obligatorio hacia Amazon RDS mediante `global-bundle.pem` y gestión aislada de credenciales vía variables de entorno (`.env`).
    * **Optimización de recursos:** Uso de `@st.cache_data` con TTL de 60 segundos para minimizar consultas redundantes a la base de datos y cierre garantizado de cursores (`try / finally`).
    * **Alta disponibilidad en producción:** Despliegue administrado mediante servicio `systemd` en Amazon EC2 con reinicio automático ante fallos.
    """)