from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import shutil
import os

from .. import crud, schemas, models
from ..database import get_db
from ..config import settings
from ..dependencies import get_current_medical_user

router = APIRouter(
    prefix="/clinical-history",
    tags=["Historia Clínica"],
)


@router.post("/", response_model=schemas.ClinicalHistory)
def create_clinical_history(
    clinical_history: schemas.ClinicalHistoryCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_medical_user),
):
    """
    Crear una nueva historia clínica para un paciente.
    Solo usuarios con rol médico pueden registrar historia clínica.
    """
    try:
        return crud.create_clinical_history(
            db=db,
            clinical_history=clinical_history,
            medico_id=current_user.id,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "/patient/{patient_id}",
    response_model=List[schemas.ClinicalHistory],
)
def get_clinical_history_by_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_medical_user),
):
    """
    Obtener todas las historias clínicas de un paciente,
    ordenadas de más reciente a más antigua.
    """
    histories = crud.get_clinical_history_by_patient(db, patient_id=patient_id)
    return histories


@router.post("/{history_id}/attachments")
async def upload_clinical_attachment(
    history_id: int,
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_medical_user),
):
    """
    Subir un archivo adjunto a una historia clínica (PDF, imágenes, etc.).
    """

    # Verificar que la historia clínica existe
    from ..models import ClinicalHistory, ClinicalHistoryAttachment

    history = (
        db.query(ClinicalHistory)
        .filter(ClinicalHistory.id == history_id)
        .first()
    )
    if not history:
        raise HTTPException(
            status_code=404, detail="Historia clínica no encontrada"
        )

    # Crear directorio si no existe
    upload_dir = os.path.join(settings.UPLOAD_DIR, "clinical_attachments")
    os.makedirs(upload_dir, exist_ok=True)

    # Generar nombre único
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{history_id}_{int(datetime.now().timestamp())}{file_extension}"
    file_path = os.path.join(upload_dir, unique_filename)

    # Guardar archivo en disco
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Crear registro en base de datos
    attachment = ClinicalHistoryAttachment(
        historia_clinica_id=history_id,
        nombre_archivo=file.filename,
        tipo_archivo=file.content_type,
        url_archivo=f"/uploads/clinical_attachments/{unique_filename}",
        descripcion=description,
    )
    db.add(attachment)
    db.commit()

    return {
        "message": "Archivo subido exitosamente",
        "filename": file.filename,
        "url": attachment.url_archivo,
    }
