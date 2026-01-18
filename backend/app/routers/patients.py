from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import logging

from .. import crud, schemas, models
from ..database import get_db
from ..dependencies import get_current_active_user

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/", response_model=schemas.Patient)
def create_patient(
    patient: schemas.PatientCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
):
    """Crear un nuevo paciente"""
    try:
        return crud.create_patient(db=db, patient=patient, user_id=current_user.id)
    except Exception as e:
        logger.error(f"Error creating patient: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=List[schemas.Patient])
def read_patients(
    skip: int = 0,
    limit: int = 100,
    empresa_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
):
    """Obtener lista de pacientes"""
    patients = crud.get_patients(db, skip=skip, limit=limit, empresa_id=empresa_id)
    return patients


@router.get("/{dni}", response_model=schemas.Patient)
def read_patient_by_dni(
    dni: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
):
    """Obtener paciente por DNI"""
    patient = crud.get_patient_by_dni(db, dni=dni)
    if patient is None:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    return patient


@router.get("/{patient_id}/admissions", response_model=List[schemas.Admission])
def read_patient_admissions(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
):
    """Obtener admisiones de un paciente"""
    admissions = crud.get_patient_admissions(db, patient_id=patient_id)
    return admissions


@router.post("/{dni}/search")
def search_patient(
    dni: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
):
    """Buscar paciente por DNI (para admisiones)"""
    patient = crud.get_patient_by_dni(db, dni=dni)
    if patient:
        return {
            "found": True,
            "patient": patient,
            "message": "Paciente encontrado",
        }
    else:
        return {
            "found": False,
            "message": "Paciente no encontrado. ¿Desea registrarlo?",
        }


@router.put("/{patient_id}", response_model=schemas.Patient)
def update_patient(
    patient_id: int,
    patient_update: schemas.PatientCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
):
    """Actualizar datos del paciente"""
    updated_patient = crud.update_patient(
        db, patient_id=patient_id, patient_update=patient_update
    )
    if updated_patient is None:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    return updated_patient
