from pathlib import Path
from conexion import conectar

conn = conectar()
cursor = conn.cursor()

cursor.executescript("""
DROP TABLE IF EXISTS detalle_ventas;
DROP TABLE IF EXISTS detalle_pedidos;
DROP TABLE IF EXISTS productos_has_proveedores;
DROP TABLE IF EXISTS inventario;
DROP TABLE IF EXISTS pedidos;
DROP TABLE IF EXISTS ventas;
DROP TABLE IF EXISTS productos;
DROP TABLE IF EXISTS proveedores;
DROP TABLE IF EXISTS departamentos;

CREATE TABLE departamentos (
  id_departamento INTEGER PRIMARY KEY,
  nombre_departamento TEXT
);
INSERT INTO departamentos VALUES
(1,'Abarrotes'),(2,'Bebidas'),(3,'Lacteos'),(4,'Limpieza'),(5,'Higiene personal');

CREATE TABLE proveedores (
  id_proveedores INTEGER PRIMARY KEY,
  nombre_proveedor TEXT
);
INSERT INTO proveedores VALUES
(1, 'Distribuidora Central del Norte'),
(2, 'Bebidas y Refrescos SA'),
(3, 'Lacteos del Valle'),
(4, 'Quimicos y Limpieza Express'),
(5, 'Cuidado Personal Global');

CREATE TABLE productos (
  id_producto INTEGER PRIMARY KEY,
  nombre_producto TEXT,
  codigo TEXT,
  precio REAL,
  unidad_de_medida TEXT,
  departamento_id_departamento INTEGER
);
INSERT INTO productos VALUES
(101, 'Arroz Super Extra 1kg', 'ABR-001', 28.50, 'Bolsa', 1),
(102, 'Frijol Negro 1kg', 'ABR-002', 36.00, 'Bolsa', 1),
(103, 'Aceite Vegetal 900ml', 'ABR-003', 44.00, 'Botella', 1),
(201, 'Agua Natural 1.5L', 'BEB-001', 16.00, 'Botella', 2),
(202, 'Refresco Cola 2L', 'BEB-002', 34.00, 'Botella', 2),
(203, 'Jugo de Naranja 1L', 'BEB-003', 26.50, 'Carton', 2),
(301, 'Leche Entera 1L', 'LAC-001', 27.00, 'Carton', 3),
(302, 'Yogurt Natural 1kg', 'LAC-002', 45.00, 'Bote', 3),
(303, 'Queso Panela 400g', 'LAC-003', 58.00, 'Paquete', 3),
(401, 'Detergente en Polvo 1kg', 'LIM-001', 42.00, 'Bolsa', 4),
(402, 'Cloro Desinfectante 1L', 'LIM-002', 19.50, 'Botella', 4),
(501, 'Shampoo Hidratante 700ml', 'HIG-001', 68.00, 'Botella', 5),
(502, 'Jabon de Tocador Pack 3', 'HIG-002', 39.00, 'Paquete', 5);

CREATE TABLE inventario (
  stock INTEGER,
  stock_min INTEGER,
  stock_max INTEGER,
  productos_id_producto INTEGER PRIMARY KEY
);
INSERT INTO inventario (productos_id_producto, stock, stock_min, stock_max) VALUES
(101, 85, 30, 150),(102, 18, 25, 120),(103, 60, 20, 100),
(201, 140, 50, 300),(202, 22, 40, 200),(203, 55, 20, 100),
(301, 15, 35, 150),(302, 42, 15, 80),(303, 28, 15, 60),
(401, 70, 25, 120),(402, 12, 30, 150),(501, 48, 15, 90),(502, 65, 20, 100);

CREATE TABLE productos_has_proveedores (
  proveedores_id_proveedores INTEGER,
  costo_compra REAL,
  tiempo_entrega INTEGER,
  productos_id_producto INTEGER,
  PRIMARY KEY (proveedores_id_proveedores, productos_id_producto)
);
INSERT INTO productos_has_proveedores (proveedores_id_proveedores, productos_id_producto, costo_compra, tiempo_entrega) VALUES
(1, 101, 20.00, 2),(1, 102, 25.50, 2),(1, 103, 31.00, 3),
(2, 201, 9.50, 1),(2, 202, 23.00, 1),(2, 203, 18.00, 2),
(3, 301, 19.50, 1),(3, 302, 32.00, 2),(3, 303, 41.00, 2),
(4, 401, 29.00, 3),(4, 402, 12.00, 2),(5, 501, 46.00, 4),(5, 502, 26.00, 3);

CREATE TABLE pedidos (
  id_pedidos INTEGER PRIMARY KEY,
  fecha TEXT,
  estado TEXT,
  proveedores_id_proveedores INTEGER
);
INSERT INTO pedidos VALUES
(1, '2026-12-08 09:30:00', 'Entregado', 1),
(2, '2026-12-10 11:00:00', 'Entregado', 2),
(3, '2026-12-12 14:15:00', 'En transito', 3),
(4, '2026-12-13 16:00:00', 'Pendiente', 4);

CREATE TABLE detalle_pedidos (
  cantidad_solicitada INTEGER,
  pedidos_id_pedidos INTEGER,
  productos_id_producto INTEGER,
  cantidad_recibida INTEGER DEFAULT 0,
  PRIMARY KEY (pedidos_id_pedidos, productos_id_producto)
);
INSERT INTO detalle_pedidos (pedidos_id_pedidos, productos_id_producto, cantidad_solicitada, cantidad_recibida) VALUES
(1, 101, 100, 100),(1, 102, 80, 75),(2, 201, 200, 200),
(2, 202, 150, 150),(3, 301, 100, 0),(3, 303, 40, 0),(4, 402, 100, 0);

CREATE TABLE ventas (
  id_ventas INTEGER PRIMARY KEY,
  fecha TEXT,
  total REAL
);
INSERT INTO ventas VALUES
(1001, '2026-12-09 10:15:00', 246.50),(1002, '2026-12-09 17:40:00', 318.00),
(1003, '2026-12-10 12:20:00', 412.00),(1004, '2026-12-11 15:10:00', 289.50),
(1005, '2026-12-12 13:05:00', 534.00),(1006, '2026-12-13 18:30:00', 475.50),
(1007, '2026-12-14 11:45:00', 392.00);

CREATE TABLE detalle_ventas (
  cantidad INTEGER,
  precio_unitario REAL,
  ventas_id_ventas INTEGER,
  productos_id_producto INTEGER,
  PRIMARY KEY (ventas_id_ventas, productos_id_producto)
);
INSERT INTO detalle_ventas (ventas_id_ventas, productos_id_producto, cantidad, precio_unitario) VALUES
(1001, 101, 3, 28.50),(1001, 201, 5, 16.00),(1001, 301, 3, 27.00),
(1002, 202, 4, 34.00),(1002, 303, 2, 58.00),(1002, 401, 1, 42.00),(1002, 201, 1, 24.00),
(1003, 501, 3, 68.00),(1003, 103, 2, 44.00),(1003, 102, 3, 36.00),(1003, 402, 1, 12.00),
(1004, 302, 3, 45.00),(1004, 203, 4, 26.50),(1004, 101, 1, 28.50),(1004, 402, 1, 20.00),
(1005, 501, 4, 68.00),(1005, 303, 3, 58.00),(1005, 103, 2, 44.00),
(1006, 202, 6, 34.00),(1006, 102, 4, 36.00),(1006, 301, 3, 27.00),(1006, 201, 2, 23.25),
(1007, 401, 4, 42.00),(1007, 502, 4, 39.00),(1007, 501, 1, 68.00);
""")

conn.commit()
conn.close()
print("✅ Base de datos SQLite creada con éxito.")