from conexion import conectar

conexion = conectar()

if conexion is not None:
    print("Conexión exitosa con Amazon RDS")

    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM departamentos")

    departamentos = cursor.fetchall()

    print("\nDEPARTAMENTOS REGISTRADOS")
    print("------------------------")

    for departamento in departamentos:
        print(departamento)

    cursor.close()
    conexion.close()

    print("\nConexión cerrada correctamente")

else:
    print("No se pudo conectar a la base de datos")