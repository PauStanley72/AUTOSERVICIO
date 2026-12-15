import sqlite3
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
from pathlib import Path
import os

ruta = Path(__file__).resolve().parent
load_dotenv(ruta / ".env")

def conectar():
    host = os.getenv("DB_HOST", "sqlite")

    if host == "sqlite":
        db_path = ruta / "tienda_autoservicio.db"
        return sqlite3.connect(db_path)

    try:
        config = {
            "host": host,
            "port": int(os.getenv("DB_PORT", "3306")),
            "user": os.getenv("DB_USER"),
            "password": os.getenv("DB_PASSWORD"),
            "database": os.getenv("DB_NAME", "tienda_autoservicio"),
            "connection_timeout": 10
        }
        if "amazonaws.com" in host:
            config["ssl_ca"] = str(ruta / "global-bundle.pem")
            config["ssl_verify_cert"] = True
            config["ssl_verify_identity"] = True

        return mysql.connector.connect(**config)
    except Error as error:
        print("Error de conexión:", error)
        return None