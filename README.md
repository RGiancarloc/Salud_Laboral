# 🏥 Sistema Inteligente de Salud Laboral

Sistema integral para la gestión de salud ocupacional, desarrollado en cumplimiento de la Ley N° 29783 de Seguridad y Salud en el Trabajo en Perú.

## 📋 Características Principales

### Módulos Implementados
1. **🔐 Configuración y Administración** - Gestión de usuarios, roles y configuración del sistema
2. **📝 Admisiones y Turnos** - Registro de pacientes, programación de citas y gestión de turnos
3. **🏥 Historia Clínica Ocupacional** - Repositorio centralizado de información médica
4. **🔬 Laboratorio Clínico** - Gestión de muestras y resultados de análisis
5. **✅ Concepto de Aptitud** - Generación de informes médicos con firma digital
6. **💰 Facturación y Tesorería** - Gestión financiera y control de pagos
7. **📦 Inventario y Logística** - Control de insumos y seguimiento de servicios

## 🚀 Instalación Rápida

### Requisitos Previos
- Python 3.11+
- PostgreSQL 15+
- Docker y Docker Compose (opcional)

### Método 1: Docker (Recomendado)
```bash
# 1. Clonar repositorio
git clone https://github.com/tu-usuario/salud-laboral.git
cd salud-laboral-python

# 2. Configurar variables de entorno
cp .env.example .env
# Editar .env con tus configuraciones

# 3. Iniciar con Docker Compose
docker-compose up -d

# 4. Acceder a las aplicaciones:
#   API: http://localhost:8000
#   API Docs: http://localhost:8000/docs
#   Frontend: http://localhost:8501
#   n8n (opcional): http://localhost:5678
#   pgAdmin (opcional): http://localhost:5050