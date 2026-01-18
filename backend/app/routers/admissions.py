from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
import logging
from datetime import datetime

from .. import crud, schemas, models 
from ..database import get_db
from ..dependencies import get_current_user
from ..utils import send_admission_confirmation

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/", response_model=schemas.Admission)
def create_admission(
    admission: schemas.AdmissionCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Crear una nueva admisión"""
    try:
        # Crear la admisión
        db_admission = crud.create_admission(db=db, admission=admission, user_id=current_user.id)
        
        # Enviar confirmación en segundo plano
        background_tasks.add_task(
            send_admission_confirmation,
            admission_id=db_admission.id,
            patient_email=db_admission.paciente.email,
            admission_date=db_admission.fecha_admision
        )
        
        return db_admission
        
    except Exception as e:
        logger.error(f"Error creating admission: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[schemas.Admission])
def read_admissions(
    skip: int = 0,
    limit: int = 100,
    estado: str = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Obtener lista de admisiones"""
    admissions = crud.get_admissions(db, skip=skip, limit=limit, estado=estado)
    return admissions

@router.get("/pending", response_model=List[schemas.Admission])
def read_pending_admissions(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Obtener admisiones pendientes"""
    admissions = crud.get