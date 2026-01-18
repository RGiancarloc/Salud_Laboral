#!/usr/bin/env python3
"""
Script para configuración inicial de la base de datos
"""
import subprocess
import sys
import os
from pathlib import Path

def check_dependencies():
    """Verifica dependencias necesarias"""
    print("🔍 Verificando dependencias...")
    
    dependencies = [
        ("PostgreSQL", ["psql", "--version"]),
        ("Python", ["python", "--version"]),
        ("pip", ["pip", "--version"])
    ]
    
    for name, cmd in dependencies:
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"  ✅ {name}: {result.stdout.strip()}")
            else:
                print(f"  ❌ {name}: No encontrado")
                return False
        except FileNotFoundError:
            print(f"  ❌ {name}: No encontrado")
            return False
    
    return True

def create_venv():
    """Crea entorno virtual si no existe"""
    venv_path = Path(".venv")
    
    if not venv_path.exists():
        print("🐍 Creando entorno virtual...")
        subprocess.run([sys.executable, "-m", "venv", ".venv"])
        print("  ✅ Entorno virtual creado")
    else:
        print("  ✅ Entorno virtual ya existe")
    
    return True

def install_requirements():
    """Instala dependencias del proyecto"""
    print("📦 Instalando dependencias...")
    
    # Determinar pip del entorno virtual
    if os.name == 'nt':  # Windows
        pip_path = ".venv/Scripts/pip"
    else:  # Linux/Mac
        pip_path = ".venv/bin/pip"
    
    # Instalar dependencias del backend
    backend_req = "backend/requirements.txt"
    if Path(backend_req).exists():
        print(f"  📁 Backend: {backend_req}")
        result = subprocess.run([pip_path, "install", "-r", backend_req])
        if result.returncode != 0:
            print("  ❌ Error instalando dependencias del backend")
            return False
    
    # Instalar dependencias del frontend
    frontend_req = "frontend/requirements.txt"
    if Path(frontend_req).exists():
        print(f"  📁 Frontend: {frontend_req}")
        result = subprocess.run([pip_path, "install", "-r", frontend_req])
        if result.returncode != 0:
            print("  ❌ Error instalando dependencias del frontend")
            return False
    
    print("  ✅ Dependencias instaladas")
    return True

def setup_env_file():
    """Configura archivo .env"""
    print("⚙️ Configurando variables de entorno...")
    
    env_example = Path(".env.example")
    env_file = Path(".env")
    
    if not env_file.exists():
        if env_example.exists():
            # Copiar .env.example a .env
            with open(env_example, 'r') as src:
                content = src.read()
            
            with open(env_file, 'w') as dst:
                dst.write(content)
            
            print("  ✅ Archivo .env creado desde .env.example")
            print("  ⚠️  Por favor, edita el archivo .env con tus configuraciones")
        else:
            print("  ⚠️  Archivo .env.example no encontrado")
            print("  📝 Creando archivo .env básico...")
            
            env_content = """# Configuración de Base de Datos
DB_HOST=localhost
DB_PORT=5432
DB_NAME=salud_laboral
DB_USER=postgres
DB_PASSWORD=postgres

# Configuración de la API
API_HOST=0.0.0.0
API_PORT=8000
API_URL=http://localhost:8000

# Configuración de Seguridad
SECRET_KEY=tu_clave_secreta_aqui_cambiala_en_produccion
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Configuración de Email (para notificaciones)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=tu_email@gmail.com
SMTP_PASSWORD=tu_password
EMAIL_FROM=noreply@clinicaocupacional.com

# Configuración de n8n
N8N_WEBHOOK_URL=http://localhost:5678/webhook
N8N_WEBHOOK_RESULTS_READY_URL=http://localhost:5678/webhook/results-ready
N8N_WEBHOOK_CONCEPT_READY_URL=http://localhost:5678/webhook/concept-ready

# Configuración de Almacenamiento
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=10485760  # 10MB

# Configuración de la Clínica
CLINICA_NOMBRE=Clínica Ocupacional Integral
CLINICA_RUC=20123456789
CLINICA_DIRECCION=Av. Ejemplo 123, Lima
CLINICA_TELEFONO=01-2345678
CLINICA_EMAIL=info@clinicaocupacional.com
"""
            
            with open(env_file, 'w') as f:
                f.write(env_content)
            
            print("  ✅ Archivo .env creado")
            print("  ⚠️  IMPORTANTE: Edita el archivo .env con tus configuraciones reales")
    else:
        print("  ✅ Archivo .env ya existe")
    
    return True

def initialize_database():
    """Inicializa la base de datos"""
    print("🗄️ Inicializando base de datos...")
    
    # Ejecutar script de inicialización
    init_script = Path("database/init_db.py")
    
    if init_script.exists():
        # Usar Python del entorno virtual
        if os.name == 'nt':  # Windows
            python_path = ".venv/Scripts/python"
        else:  # Linux/Mac
            python_path = ".venv/bin/python"
        
        result = subprocess.run([python_path, str(init_script)])
        
        if result.returncode == 0:
            print("  ✅ Base de datos inicializada")
            return True
        else:
            print("  ❌ Error inicializando base de datos")
            return False
    else:
        print("  ❌ Script de inicialización no encontrado")
        return False

def create_directories():
    """Crea directorios necesarios"""
    print("📁 Creando directorios...")
    
    directories = [
        "uploads",
        "uploads/documents",
        "uploads/reports",
        "uploads/laboratory",
        "logs",
        "temp"
    ]
    
    for dir_path in directories:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"  ✅ {dir_path}")
    
    return True

def display_next_steps():
    """Muestra próximos pasos"""
    print("\n" + "="*60)
    print("✨ CONFIGURACIÓN COMPLETADA ✨")
    print("="*60)
    print("\n📋 PRÓXIMOS PASOS:")
    print("1. Edita el archivo .env con tus configuraciones reales")
    print("   - Base de datos PostgreSQL")
    print("   - Configuración de email para notificaciones")
    print("   - Clave secreta para JWT")
    print("\n2. Activa el entorno virtual:")
    print("   Windows: .venv\\Scripts\\activate")
    print("   Linux/Mac: source .venv/bin/activate")
    print("\n3. Inicia los servicios:")
    print("   Backend (FastAPI): python backend/app/main.py")
    print("   Frontend (Streamlit): streamlit run frontend/streamlit_app.py")
    print("   n8n (opcional): npx n8n")
    print("\n4. Accede a las aplicaciones:")
    print("   API: http://localhost:8000")
    print("   API Docs: http://localhost:8000/docs")
    print("   Frontend: http://localhost:8501")
    print("\n5. Usuarios de prueba:")
    print("   - Administrador: admin / admin123")
    print("   - Médico: medico1 / medico123")
    print("   - Admisiones: admisiones1 / admisiones123")
    print("   - Laboratorio: lab1 / lab123")
    print("\n🚀 ¡Listo para comenzar!")

def main():
    """Función principal"""
    print("🚀 CONFIGURADOR DEL SISTEMA DE SALUD LABORAL")
    print("="*60)
    
    steps = [
        ("Verificar dependencias", check_dependencies),
        ("Crear entorno virtual", create_venv),
        ("Instalar dependencias", install_requirements),
        ("Configurar variables", setup_env_file),
        ("Crear directorios", create_directories),
        ("Inicializar base de datos", initialize_database)
    ]
    
    for step_name, step_func in steps:
        print(f"\n📝 {step_name}...")
        if not step_func():
            print(f"\n❌ Error en: {step_name}")
            print("💡 Solución: Revisa los mensajes de error y corrige los problemas.")
            sys.exit(1)
    
    display_next_steps()

if __name__ == "__main__":
    main()