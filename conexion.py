import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
from pathlib import Path
import os

# Obtener la ruta del proyecto
ruta = Path(__file__).resolve().parent

# Cargar las variables del archivo .env
load_dotenv(ruta / ".env")

# Función para conectar con Amazon RDS
def conectar():
    try:
        conexion = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
            ssl_ca=str(ruta / "global-bundle.pem"),
            ssl_verify_cert=True,
            ssl_verify_identity=True,
            connection_timeout=10
        )

        return conexion

    except Error as error:
        print("Error de conexión:", error)
        return None