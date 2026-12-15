from decimal import Decimal
import pandas as pd
import streamlit as st
from conexion import conectar

def _ejecutar_query(conn, sql: str) -> pd.DataFrame:
    """Ejecuta una consulta SQL de forma segura y normaliza tipos Decimal de MySQL a float."""
    cursor = conn.cursor()
    try:
        cursor.execute(sql)
        columnas = [desc[0] for desc in cursor.description]
        filas = [
            tuple(float(val) if isinstance(val, Decimal) else val for val in fila)
            for fila in cursor.fetchall()
        ]
        return pd.DataFrame(filas, columns=columnas)
    finally:
        cursor.close()

@st.cache_data(ttl=60, show_spinner="Consultando indicadores en tiempo real...")
def obtener_metricas_dashboard() -> dict[str, pd.DataFrame] | None:
    """Obtiene todas las vistas analíticas desde Amazon RDS o SQLite local."""
    conn = conectar()
    if conn is None:
        return None

    queries = {
        "ventas_dept": """
            SELECT d.nombre_departamento AS departamento,
                   SUM(dv.cantidad) AS unidades_vendidas,
                   SUM(dv.cantidad * dv.precio_unitario) AS ingresos_totales
            FROM detalle_ventas dv
            JOIN productos p ON dv.productos_id_producto = p.id_producto
            JOIN departamentos d ON p.departamento_id_departamento = d.id_departamento
            GROUP BY d.nombre_departamento
            ORDER BY ingresos_totales DESC;
        """,
        "ventas_tiempo": """
            SELECT substr(fecha, 1, 10) AS dia,
                   COUNT(id_ventas) AS tickets,
                   SUM(total) AS ventas_dia
            FROM ventas
            GROUP BY substr(fecha, 1, 10)
            ORDER BY dia ASC;
        """,
        "inventario_riesgo": """
            SELECT p.codigo,
                   p.nombre_producto,
                   d.nombre_departamento AS departamento,
                   i.stock,
                   i.stock_min,
                   i.stock_max,
                   ROUND((CAST(i.stock AS FLOAT) / i.stock_max) * 100, 1) AS porcentaje_ocupacion,
                   CASE
                       WHEN i.stock <= i.stock_min THEN '🔴 Crítico (Reordenar)'
                       WHEN i.stock <= i.stock_min * 1.3 THEN '🟡 Precaución'
                       ELSE '🟢 Óptimo'
                   END AS estado_stock
            FROM inventario i
            JOIN productos p ON i.productos_id_producto = p.id_producto
            JOIN departamentos d ON p.departamento_id_departamento = d.id_departamento
            ORDER BY (i.stock - i.stock_min) ASC;
        """,
        "rentabilidad": """
            SELECT p.nombre_producto,
                   d.nombre_departamento AS departamento,
                   p.precio AS precio_venta,
                   php.costo_compra,
                   (p.precio - php.costo_compra) AS margen_unitario,
                   ROUND(((p.precio - php.costo_compra) / p.precio) * 100, 1) AS margen_porcentaje,
                   pr.nombre_proveedor AS proveedor,
                   php.tiempo_entrega AS dias_entrega
            FROM productos p
            JOIN departamentos d ON p.departamento_id_departamento = d.id_departamento
            JOIN productos_has_proveedores php ON p.id_producto = php.productos_id_producto
            JOIN proveedores pr ON php.proveedores_id_proveedores = pr.id_proveedores
            ORDER BY margen_porcentaje DESC;
        """,
        "pedidos": """
            SELECT pe.id_pedidos AS id_pedido,
                   pe.fecha,
                   pr.nombre_proveedor AS proveedor,
                   pe.estado,
                   SUM(dp.cantidad_solicitada) AS total_solicitado,
                   SUM(dp.cantidad_recibida) AS total_recibido
            FROM pedidos pe
            JOIN proveedores pr ON pe.proveedores_id_proveedores = pr.id_proveedores
            JOIN detalle_pedidos dp ON pe.id_pedidos = dp.pedidos_id_pedidos
            GROUP BY pe.id_pedidos, pe.fecha, pr.nombre_proveedor, pe.estado
            ORDER BY pe.fecha DESC;
        """
    }

    try:
        return {nombre: _ejecutar_query(conn, sql) for nombre, sql in queries.items()}
    finally:
        conn.close()