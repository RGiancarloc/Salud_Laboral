from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from contextlib import asynccontextmanager
import logging
from typing import List

from .database import engine, Base, get_db
from .routers import (
    auth, users, patients, admissions, 
    clinical_history, laboratory, fitness_concept,
    billing, inventory, logistics, tipo_examen
)
from .config import settings

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestión del ciclo de vida de la aplicación"""
    logger.info("Iniciando aplicación de Salud Laboral")
    
    # Crear tablas de la base de datos
    Base.metadata.create_all(bind=engine)
    
    yield
    
    logger.info("Cerrando aplicación")

app = FastAPI(
    title="Sistema Inteligente de Salud Laboral",
    description="API para gestión de salud ocupacional - Ley N° 29783 Perú",
    version="1.0.0",
    lifespan=lifespan
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configurar OAuth2
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")

# Registrar routers
app.include_router(auth.router, prefix="/auth", tags=["Autenticación"])
app.include_router(users.router, prefix="/admin", tags=["Usuarios"])
app.include_router(patients.router, prefix="/patients", tags=["Pacientes"])
app.include_router(admissions.router, prefix="/admissions", tags=["Admisiones"])
app.include_router(clinical_history.router, tags=["Historia Clínica"])
app.include_router(laboratory.router, prefix="/laboratory", tags=["Laboratorio"])
app.include_router(fitness_concept.router, prefix="/fitness-concept", tags=["Concepto de Aptitud"])
app.include_router(billing.router, tags=["Facturación"])
app.include_router(inventory.router, tags=["Inventario"])
app.include_router(logistics.router, tags=["Logística"])
app.include_router(tipo_examen.router, prefix="/tipo-examen", tags=["Tipo Examen"])


@app.get("/")
async def root():
    return {
        "message": "Sistema Inteligente de Salud Laboral API",
        "version": "1.0.0",
        "documentation": "/docs",
        "compliance": "Ley N° 29783 - Perú"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "salud-laboral-api"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)