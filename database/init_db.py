"""
Script de inicialización de la base de datos
"""
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import os
from dotenv import load_dotenv

load_dotenv()

def create_database():
    """Crea la base de datos si no existe"""
    # Parámetros de conexión inicial (sin base de datos específica)
    conn_params = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': os.getenv('DB_PORT', '5432'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', 'postgres')
    }
    
    database_name = os.getenv('DB_NAME', 'salud_laboral')
    
    try:
        # Conectar a PostgreSQL
        conn = psycopg2.connect(**conn_params)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Verificar si la base de datos existe
        cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{database_name}'")
        exists = cursor.fetchone()
        
        if not exists:
            print(f"Creando base de datos '{database_name}'...")
            cursor.execute(f'CREATE DATABASE {database_name}')
            print(f"✅ Base de datos '{database_name}' creada exitosamente")
        else:
            print(f"✅ Base de datos '{database_name}' ya existe")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error al crear base de datos: {e}")
        return False
    
    return True

def create_tables():
    """Crea todas las tablas del sistema"""
    try:
        # Parámetros de conexión a la base de datos específica
        conn_params = {
            'host': os.getenv('DB_HOST', 'localhost'),
            'port': os.getenv('DB_PORT', '5432'),
            'database': os.getenv('DB_NAME', 'salud_laboral'),
            'user': os.getenv('DB_USER', 'postgres'),
            'password': os.getenv('DB_PASSWORD', 'postgres')
        }
        
        conn = psycopg2.connect(**conn_params)
        cursor = conn.cursor()
        
        # Leer archivo SQL con definiciones de tablas
        with open('database/schema.sql', 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Ejecutar script SQL
        cursor.execute(sql_script)
        conn.commit()
        
        print("✅ Tablas creadas exitosamente")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"❌ Error al crear tablas: {e}")
        return False

def insert_sample_data():
    """Inserta datos de ejemplo"""
    try:
        conn_params = {
            'host': os.getenv('DB_HOST', 'localhost'),
            'port': os.getenv('DB_PORT', '5432'),
            'database': os.getenv('DB_NAME', 'salud_laboral'),
            'user': os.getenv('DB_USER', 'postgres'),
            'password': os.getenv('DB_PASSWORD', 'postgres')
        }
        
        conn = psycopg2.connect(**conn_params)
        cursor = conn.cursor()
        
        # Leer archivo SQL con datos de ejemplo
        with open('database/sample_data.sql', 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Ejecutar script SQL
        cursor.execute(sql_script)
        conn.commit()
        
        print("✅ Datos de ejemplo insertados exitosamente")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"❌ Error al insertar datos: {e}")
        return False

def main():
    """Función principal"""
    print("🚀 Inicializando base de datos del Sistema de Salud Laboral...")
    print("=" * 60)
    
    # Paso 1: Crear base de datos
    if not create_database():
        return
    
    # Paso 2: Crear tablas
    if not create_tables():
        return
    
    # Paso 3: Insertar datos de ejemplo
    insert_sample_data()
    
    print("=" * 60)
    print("✨ Base de datos inicializada exitosamente")
    print(f"📊 Nombre: {os.getenv('DB_NAME', 'salud_laboral')}")
    print(f"🌐 Host: {os.getenv('DB_HOST', 'localhost')}:{os.getenv('DB_PORT', '5432')}")

if __name__ == "__main__":
    main()