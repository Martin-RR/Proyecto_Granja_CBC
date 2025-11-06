# database.py
import mysql.connector

def conectar():
    try:
        conn = mysql.connector.connect(
            host="localhost",       
            user="root",          
            password="",            
            database="projecto_granja"  
        )
        return conn
    except mysql.connector.Error as err:
        print(f"Error al conectar a la base de datos: {err}")
        return None
