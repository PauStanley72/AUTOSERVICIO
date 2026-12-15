# Sistema de Business Intelligence y Control Operativo — Tienda de Autoservicio

Plataforma web de analítica comercial, control de inventarios y rentabilidad para tiendas de autoservicio. Centraliza la operación diaria en un modelo relacional normalizado en **Amazon RDS (MySQL 8.4)** y expone indicadores ejecutivos en tiempo real mediante **Python y Streamlit** sobre **Amazon EC2**.

---

## Problema y Solución

En comercios minoristas y tiendas de autoservicio de mediana escala, las decisiones de compra y fijación de precios suelen tomarse sin visibilidad cruzada entre ventas históricas, costos de proveedor y niveles mínimos de inventario, lo que deriva en quiebres de stock en productos de alta rotación o capital inmovilizado.

Este proyecto resuelve esa brecha mediante una arquitectura desacoplada en tres capas:

1. **Persistencia Relacional (Amazon RDS - MySQL 8.4):** Esquema normalizado de 9 tablas que vincula catálogo, departamentos, proveedores, costos de adquisición, inventario con umbrales operativos (`stock_min` / `stock_max`), órdenes de compra y detalle de tickets de venta.
2. **Capa de Acceso y Analítica (`conexion.py` / `consultas.py`):** Consultas SQL agregadas con protección ante inyección de dependencias, normalización de tipos numéricos y respaldo automático a SQLite local en entornos sin conectividad cloud.
3. **Interfaz Ejecutiva (`main.py`):** Tablero interactivo con filtros dinámicos por departamento y rango de fechas, alertas tempranas de reabasto, matriz de rentabilidad por margen neto y seguimiento de pedidos a proveedores.

---

## Arquitectura en AWS

```text
[ Navegador / Usuario ]
         │  HTTP :8501
         ▼
[ Amazon EC2 (Ubuntu 24.04 LTS - t3.micro) ]
   ├── Servicio systemd (autoservicio.service)
   └── Aplicación Python (Streamlit + Pandas + Plotly)
         │  MySQL Protocol + TLS/SSL (global-bundle.pem) :3306
         ▼
[ Amazon RDS (MySQL 8.4 - db.t4g.micro) ]
   └── Base de datos: tienda_autoservicio (9 tablas relacionales)
 ```

## Decisiones Técnicas y Seguridad
- Cifrado en tránsito: La conexión entre EC2 y RDS exige validación TLS mediante la entidad certificadora oficial de AWS (global-bundle.pem).

- Gestión de secretos: Ninguna credencial reside en el código fuente. La configuración se inyecta mediante variables de entorno (.env excluido del control de versiones) y EnvironmentFile en systemd.

- Disponibilidad del servicio: El servidor web opera bajo un demonio systemd configurado con reinicio automático (Restart=always) ante caídas o reinicios de instancia.

- Optimización de recursos: Dimensionado dentro de AWS Free Tier (t3.micro + db.t4g.micro con almacenamiento SSD gp2 de 20 GiB).

## Estructura del Repositorio

```text
AUTOSERVICIO/
├── .streamlit/
│   └── config.toml           # Configuración visual y tema del tablero
├── conexion.py               # Gestión de conexión MySQL (SSL) y fallback SQLite
├── consultas.py              # Capa de consultas analíticas y agregaciones KPI
├── main.py                   # Interfaz de usuario, filtros y visualizaciones Plotly
├── cargar_rds.py             # Script de inicialización y carga de datos sintéticos en RDS
├── tienda_autoservicio.sql   # DDL del esquema relacional de 9 tablas
├── datos_prueba.sql          # Dataset base en SQL estándar
├── global-bundle.pem         # Certificado raíz CA de Amazon RDS para conexiones TLS
├── requirements.txt          # Dependencias fijadas de Python
├── .env.example              # Plantilla de variables de entorno requeridas
└── .gitignore                # Exclusión de credenciales, entornos virtuales y BD locales
```

## Modelo de Datos
- El motor relacional (tienda_autoservicio) está compuesto por 9 entidades principales:

- Catálogo y Organización: departamentos, productos, proveedores, productos_has_proveedores (relaciona costo de compra y tiempo de entrega por proveedor).

- Control de Almacén: inventario (control de existencias actuales frente a puntos de reorden stock_min y capacidad stock_max).

- Operación Comercial y Abasto: ventas, detalle_ventas, pedidos, detalle_pedidos.

## Módulos del Tablero
1. Resumen Ejecutivo: KPIs de ingresos totales, tickets emitidos, ticket promedio, margen bruto estimado y evolución diaria de ventas.

2. Ventas por Departamento: Distribución de ingresos y volumen de unidades desplazadas por categoría y ranking de productos líderes.

3. Alertas de Inventario: Detección automática de SKU por debajo del mínimo operativo con cálculo sugerido de reposición hasta nivel óptimo.

4. Rentabilidad y Proveedores: Análisis de dispersión costo vs. precio de venta por margen porcentual y monitoreo de estado de órdenes de compra.

## Instalación y Despliegue Local
### Requisitos previos
* Python 3.11 o superior

* Acceso a una instancia MySQL 8.x (o ejecución en modo local con SQLite)


# 1. Clonar el repositorio
git clone [https://github.com/PauStanley72/AUTOSERVICIO.git](https://github.com/PauStanley72/AUTOSERVICIO.git)
cd AUTOSERVICIO

# 2. Crear y activar entorno virtual
python -m venv venv
* source venv/bin/activate ->        **Linux / macOS**
* venv\Scripts\activate    ->      **Windows**

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
cp .env.example .env    # **Editar .env con los parámetros de conexión a MySQL / Amazon RDS**

# 5. (Opcional) Inicializar tablas y datos de prueba en RDS
python cargar_rds.py

# 6. Iniciar la aplicación
streamlit run main.py

## Despliegue en Producción (Amazon EC2)
Para ejecutar la aplicación como servicio persistente en Ubuntu Server:

```text

sudo tee /etc/systemd/system/autoservicio.service > /dev/null << 'EOF'
[Unit]
Description=Dashboard BI Tienda de Autoservicio
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/AUTOSERVICIO
EnvironmentFile=/home/ubuntu/AUTOSERVICIO/.env
ExecStart=/home/ubuntu/AUTOSERVICIO/venv/bin/streamlit run main.py --server.port 8501 --server.address 0.0.0.0
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now autoservicio

```
## La interfaz queda expuesta en http://3.15.225.254:8501/.

## Equipo Pumas10

| Integrante | Rol y Responsabilidades | Contacto                                                                                                                |
| :--- | :--- |:------------------------------------------------------------------------------------------------------------------------|
| **Luis Enrique Solís Rocha** | Ingeniería de Datos, Infraestructura AWS (RDS/EC2) y Desarrollo Backend/BI | [luisenriquesolisrocha02@gmail.com](mailto:luisenriquesolisrocha02@gmail.com)  [GitHub](https://github.com/LESRLUEN)                                         |
| **Paulina Horta Tamayo** | Diseño de Base de Datos Relacional, Modelado de Negocio y Documentación | [paulinatamayo08@aragon.unam.mx](mailto:paulinatamayo08@aragon.unam.mx) [GitHub](https://github.com/PauStanley72) |