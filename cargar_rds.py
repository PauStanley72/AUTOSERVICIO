import random
from datetime import datetime, timedelta
from conexion import conectar

random.seed(42)

conn = conectar()
if conn is None:
    raise RuntimeError("❌ No se pudo conectar a Amazon RDS. Revisa tu .env y el puerto 3306.")

cursor = conn.cursor()

# 1. Crear BD y estructura limpia compatible al 100% con MySQL 8.4
cursor.execute("CREATE DATABASE IF NOT EXISTS tienda_autoservicio CHARACTER SET utf8mb4;")
cursor.execute("USE tienda_autoservicio;")

cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
for tabla in [
    "detalle_ventas", "detalle_pedidos", "productos_has_proveedores",
    "inventario", "pedidos", "ventas", "productos", "proveedores", "departamentos"
]:
    cursor.execute(f"DROP TABLE IF EXISTS {tabla};")
cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")

tablas_sql = [
    """
    CREATE TABLE departamentos (
        id_departamento INT NOT NULL AUTO_INCREMENT,
        nombre_departamento VARCHAR(100) NOT NULL,
        PRIMARY KEY (id_departamento)
    ) ENGINE=InnoDB;
    """,
    """
    CREATE TABLE proveedores (
        id_proveedores INT NOT NULL AUTO_INCREMENT,
        nombre_proveedor VARCHAR(150) NOT NULL,
        PRIMARY KEY (id_proveedores)
    ) ENGINE=InnoDB;
    """,
    """
    CREATE TABLE productos (
        id_producto INT NOT NULL AUTO_INCREMENT,
        nombre_producto VARCHAR(150) NOT NULL,
        codigo VARCHAR(45) NOT NULL,
        precio DECIMAL(10,2) NOT NULL,
        unidad VARCHAR(45) NOT NULL,
        departamento_id_departamento INT NOT NULL,
        PRIMARY KEY (id_producto),
        INDEX idx_prod_dept (departamento_id_departamento),
        CONSTRAINT fk_productos_departamentos
            FOREIGN KEY (departamento_id_departamento) REFERENCES departamentos (id_departamento)
    ) ENGINE=InnoDB;
    """,
    """
    CREATE TABLE inventario (
        id_inventario INT NOT NULL AUTO_INCREMENT,
        productos_id_producto INT NOT NULL,
        stock INT NOT NULL,
        stock_min INT NOT NULL,
        stock_max INT NOT NULL,
        PRIMARY KEY (id_inventario),
        INDEX idx_inv_prod (productos_id_producto),
        CONSTRAINT fk_inventario_productos
            FOREIGN KEY (productos_id_producto) REFERENCES productos (id_producto)
    ) ENGINE=InnoDB;
    """,
    """
    CREATE TABLE productos_has_proveedores (
        proveedores_id_proveedores INT NOT NULL,
        productos_id_producto INT NOT NULL,
        costo_compra DECIMAL(10,2) NOT NULL,
        tiempo_entrega INT NOT NULL,
        PRIMARY KEY (proveedores_id_proveedores, productos_id_producto),
        INDEX idx_php_prod (productos_id_producto),
        CONSTRAINT fk_php_proveedores
            FOREIGN KEY (proveedores_id_proveedores) REFERENCES proveedores (id_proveedores),
        CONSTRAINT fk_php_productos
            FOREIGN KEY (productos_id_producto) REFERENCES productos (id_producto)
    ) ENGINE=InnoDB;
    """,
    """
    CREATE TABLE pedidos (
        id_pedidos INT NOT NULL AUTO_INCREMENT,
        fecha DATETIME NOT NULL,
        estado VARCHAR(45) NOT NULL,
        proveedores_id_proveedores INT NOT NULL,
        PRIMARY KEY (id_pedidos),
        INDEX idx_ped_prov (proveedores_id_proveedores),
        CONSTRAINT fk_pedidos_proveedores
            FOREIGN KEY (proveedores_id_proveedores) REFERENCES proveedores (id_proveedores)
    ) ENGINE=InnoDB;
    """,
    """
    CREATE TABLE detalle_pedidos (
        id_detalle_pedido INT NOT NULL AUTO_INCREMENT,
        pedidos_id_pedidos INT NOT NULL,
        productos_id_producto INT NOT NULL,
        cantidad_solicitada INT NOT NULL,
        cantidad_recibida INT NOT NULL,
        PRIMARY KEY (id_detalle_pedido),
        INDEX idx_dp_ped (pedidos_id_pedidos),
        INDEX idx_dp_prod (productos_id_producto),
        CONSTRAINT fk_dp_pedidos
            FOREIGN KEY (pedidos_id_pedidos) REFERENCES pedidos (id_pedidos),
        CONSTRAINT fk_dp_productos
            FOREIGN KEY (productos_id_producto) REFERENCES productos (id_producto)
    ) ENGINE=InnoDB;
    """,
    """
    CREATE TABLE ventas (
        id_ventas INT NOT NULL AUTO_INCREMENT,
        fecha DATETIME NOT NULL,
        total DECIMAL(10,2) NOT NULL,
        PRIMARY KEY (id_ventas)
    ) ENGINE=InnoDB;
    """,
    """
    CREATE TABLE detalle_ventas (
        id_detalle INT NOT NULL AUTO_INCREMENT,
        ventas_id_ventas INT NOT NULL,
        productos_id_producto INT NOT NULL,
        cantidad INT NOT NULL,
        precio_unitario DECIMAL(10,2) NOT NULL,
        PRIMARY KEY (id_detalle),
        INDEX idx_dv_ventas (ventas_id_ventas),
        INDEX idx_dv_prod (productos_id_producto),
        CONSTRAINT fk_dv_ventas
            FOREIGN KEY (ventas_id_ventas) REFERENCES ventas (id_ventas),
        CONSTRAINT fk_dv_productos
            FOREIGN KEY (productos_id_producto) REFERENCES productos (id_producto)
    ) ENGINE=InnoDB;
    """
]

for ddl in tablas_sql:
    cursor.execute(ddl)

# 2. Catálogo realista de Departamentos (8) y Proveedores (10)
departamentos = [
    (1, "Abarrotes"),
    (2, "Bebidas"),
    (3, "Lácteos y Refrigerados"),
    (4, "Limpieza del Hogar"),
    (5, "Higiene y Cuidado Personal"),
    (6, "Botanas y Dulcería"),
    (7, "Panadería y Tortillería"),
    (8, "Frutas y Verduras"),
]
cursor.executemany("INSERT INTO departamentos VALUES (%s, %s)", departamentos)

proveedores = [
    (1, "Abarrotes y Granos del Centro SA"),
    (2, "Embotelladora Nacional de Bebidas"),
    (3, "Grupo Lácteo del Bajío"),
    (4, "Químicos y Detergentes Industriales"),
    (5, "Distribuidora Cosmética y Personal"),
    (6, "Comercializadora de Botanas MX"),
    (7, "Panificadora Artesanal del Valle"),
    (8, "Agroproductores Frescos del Sur"),
    (9, "Conservas y Enlatados La Costeña"),
    (10, "Mayorista Integral Punto de Venta"),
]
cursor.executemany("INSERT INTO proveedores VALUES (%s, %s)", proveedores)

# 3. 40 Productos realistas (id, nombre, codigo, precio_venta, unidad, id_dept, costo_compra, id_prov)
catalogo = [
    (101, "Arroz Súper Extra 1kg", "ABR-101", 28.50, "Bolsa", 1, 20.50, 1),
    (102, "Frijol Negro Querétaro 1kg", "ABR-102", 38.00, "Bolsa", 1, 27.00, 1),
    (103, "Aceite Vegetal Comestible 900ml", "ABR-103", 44.50, "Botella", 1, 32.00, 1),
    (104, "Azúcar Estándar 1kg", "ABR-104", 31.00, "Bolsa", 1, 22.80, 1),
    (105, "Atún en Agua Lata 140g", "ABR-105", 22.50, "Lata", 1, 15.90, 9),
    (106, "Pasta Spaghetti 200g", "ABR-106", 12.50, "Paquete", 1, 8.20, 1),
    (107, "Café Soluble Frasco 170g", "ABR-107", 89.00, "Frasco", 1, 64.00, 10),
    (108, "Salsa Catsup 370g", "ABR-108", 24.00, "Botella", 1, 16.50, 9),
    (201, "Agua Natural Purificada 1.5L", "BEB-201", 16.00, "Botella", 2, 9.50, 2),
    (202, "Refresco Cola 2.5L", "BEB-202", 39.00, "Botella", 2, 27.50, 2),
    (203, "Jugo de Naranja 100% 1L", "BEB-203", 28.00, "Cartón", 2, 19.20, 2),
    (204, "Bebida Isotónica Mora 600ml", "BEB-204", 23.50, "Botella", 2, 15.80, 2),
    (205, "Té Helado Limón 1L", "BEB-205", 21.00, "Botella", 2, 14.00, 2),
    (301, "Leche Entera Pasteurizada 1L", "LAC-301", 27.50, "Cartón", 3, 20.10, 3),
    (302, "Leche Deslactosada 1L", "LAC-302", 29.50, "Cartón", 3, 21.60, 3),
    (303, "Yogurt Natural Bebible 1kg", "LAC-303", 46.00, "Bote", 3, 32.50, 3),
    (304, "Queso Panela Fresco 400g", "LAC-304", 59.00, "Paquete", 3, 42.00, 3),
    (305, "Crema Ácida Entera 450ml", "LAC-305", 34.00, "Vaso", 3, 24.20, 3),
    (306, "Mantequilla Sin Sal 90g", "LAC-306", 25.00, "Barra", 3, 17.50, 3),
    (401, "Detergente en Polvo Multiactivo 1kg", "LIM-401", 43.00, "Bolsa", 4, 29.50, 4),
    (402, "Cloro Desinfectante Concentrado 1L", "LIM-402", 19.50, "Botella", 4, 12.20, 4),
    (403, "Suavizante de Telas Floral 850ml", "LIM-403", 32.00, "Botella", 4, 21.80, 4),
    (404, "Limpiador Multiusos Lavanda 1L", "LIM-404", 24.50, "Botella", 4, 16.00, 4),
    (405, "Papel Higiénico 4 Rollos Doble Hoja", "LIM-405", 35.00, "Paquete", 4, 24.00, 10),
    (501, "Shampoo Hidratación Profunda 700ml", "HIG-501", 69.00, "Botella", 5, 46.50, 5),
    (502, "Jabón de Tocador Neutro Pack 3", "HIG-502", 41.00, "Paquete", 5, 27.50, 5),
    (503, "Pasta Dental Triple Acción 100ml", "HIG-503", 29.00, "Tubo", 5, 19.00, 5),
    (504, "Desodorante Roll-On 50ml", "HIG-504", 38.50, "Pieza", 5, 25.50, 5),
    (601, "Papas Fritas Saladas 170g", "BOT-601", 42.00, "Bolsa", 6, 28.00, 6),
    (602, "Cacahuates Enchilados 150g", "BOT-602", 24.00, "Bolsa", 6, 15.50, 6),
    (603, "Galletas Chispas de Chocolate 240g", "BOT-603", 33.00, "Paquete", 6, 22.00, 6),
    (604, "Totopos de Maíz Horneados 280g", "BOT-604", 29.50, "Bolsa", 6, 19.50, 6),
    (701, "Pan de Caja Blanco Grande 680g", "PAN-701", 48.00, "Paquete", 7, 34.50, 7),
    (702, "Pan Integral Multigrano 680g", "PAN-702", 54.00, "Paquete", 7, 38.50, 7),
    (703, "Tortillas de Harina 10 Piezas", "PAN-703", 23.00, "Paquete", 7, 15.50, 7),
    (704, "Bollos para Hamburguesa 8 Piezas", "PAN-704", 36.00, "Paquete", 7, 24.50, 7),
    (801, "Plátano Chiapas Seleccionado", "FRU-801", 22.00, "Kilogramo", 8, 13.50, 8),
    (802, "Manzana Roja Gala", "FRU-802", 46.00, "Kilogramo", 8, 30.00, 8),
    (803, "Jitomate Saladette", "FRU-803", 29.00, "Kilogramo", 8, 18.00, 8),
    (804, "Aguacate Hass", "FRU-804", 68.00, "Kilogramo", 8, 45.00, 8),
]

criticos_ids = {102, 202, 301, 402, 503, 701, 804}

for id_p, nombre, cod, precio, unidad, id_d, costo, id_prov in catalogo:
    cursor.execute(
        "INSERT INTO productos VALUES (%s, %s, %s, %s, %s, %s)",
        (id_p, nombre, cod, precio, unidad, id_d)
    )
    stock_min = random.randint(20, 40)
    stock_max = random.randint(100, 220)
    if id_p in criticos_ids:
        stock = random.randint(6, stock_min - 2)
    else:
        stock = random.randint(stock_min + 12, int(stock_max * 0.85))

    cursor.execute(
        "INSERT INTO inventario (productos_id_producto, stock, stock_min, stock_max) VALUES (%s, %s, %s, %s)",
        (id_p, stock, stock_min, stock_max)
    )
    cursor.execute(
        "INSERT INTO productos_has_proveedores (proveedores_id_proveedores, productos_id_producto, costo_compra, tiempo_entrega) VALUES (%s, %s, %s, %s)",
        (id_prov, id_p, costo, random.randint(1, 4))
    )

# 4. Generar 180 Ventas distribuidas en los últimos 30 días
fecha_base = datetime(2026, 12, 14, 20, 0, 0)
id_venta = 1001

for dias_atras in range(29, -1, -1):
    dia_actual = fecha_base - timedelta(days=dias_atras)
    es_finde = dia_actual.weekday() in (4, 5, 6)
    tickets_dia = random.randint(7, 10) if es_finde else random.randint(4, 6)

    for _ in range(tickets_dia):
        hora = random.randint(8, 21)
        minuto = random.randint(0, 59)
        fecha_ticket = dia_actual.replace(hour=hora, minute=minuto, second=0)

        items_ticket = random.sample(catalogo, k=random.randint(2, 6))
        total_ticket = 0.0
        detalles = []

        for prod in items_ticket:
            id_p, _, _, precio, *_ = prod
            cant = random.randint(1, 5)
            subtotal = round(cant * precio, 2)
            total_ticket = round(total_ticket + subtotal, 2)
            detalles.append((id_venta, id_p, cant, precio))

        cursor.execute(
            "INSERT INTO ventas (id_ventas, fecha, total) VALUES (%s, %s, %s)",
            (id_venta, fecha_ticket.strftime("%Y-%m-%d %H:%M:%S"), total_ticket)
        )
        cursor.executemany(
            "INSERT INTO detalle_ventas (ventas_id_ventas, productos_id_producto, cantidad, precio_unitario) VALUES (%s, %s, %s, %s)",
            detalles
        )
        id_venta += 1

# 5. Generar 20 Pedidos históricos y activos a proveedores
estados_pedido = ["Entregado", "Entregado", "Entregado", "En tránsito", "Pendiente"]
for id_ped in range(1, 21):
    id_prov = ((id_ped - 1) % 10) + 1
    fecha_ped = (fecha_base - timedelta(days=random.randint(0, 25))).strftime("%Y-%m-%d %H:%M:%S")
    estado = estados_pedido[id_ped % len(estados_pedido)]

    cursor.execute(
        "INSERT INTO pedidos (id_pedidos, fecha, estado, proveedores_id_proveedores) VALUES (%s, %s, %s, %s)",
        (id_ped, fecha_ped, estado, id_prov)
    )

    prods_prov = [p for p in catalogo if p[7] == id_prov] or catalogo[:2]
    for prod in prods_prov[:2]:
        cant_sol = random.choice([40, 60, 80, 100])
        cant_rec = cant_sol if estado == "Entregado" else 0
        cursor.execute(
            "INSERT INTO detalle_pedidos (pedidos_id_pedidos, productos_id_producto, cantidad_solicitada, cantidad_recibida) VALUES (%s, %s, %s, %s)",
            (id_ped, prod[0], cant_sol, cant_rec)
        )

conn.commit()
cursor.close()
conn.close()
print("✅ Amazon RDS poblado con éxito: 9 tablas, 8 departamentos, 40 productos, ~180 ventas y 20 pedidos.")