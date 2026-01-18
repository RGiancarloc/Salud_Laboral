from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from datetime import date

from .. import crud, schemas, models
from ..database import get_db
from ..dependencies import get_current_medical_user
from ..utils import generate_concept_pdf, send_concept_notification

router = APIRouter()


@router.post("/", response_model=schemas.FitnessConcept)
def create_fitness_concept(
    concept: schemas.FitnessConceptCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_medical_user),
):
    """
    Crear un concepto de aptitud para una admisión.
    Solo usuarios con rol médico pueden crearlo.
    """
    # Crear el concepto en BD
    db_concept = crud.create_fitness_concept(
        db=db,
        concept=concept,
        medico_id=current_user.id,
    )

    # Tareas en segundo plano: generar PDF y notificar
    background_tasks.add_task(
        generate_concept_pdf,
        concept_id=db_concept.id,
        db=db,
    )
    background_tasks.add_task(
        send_concept_notification,
        concept_id=db_concept.id,
    )

    return db_concept


@router.post("/{concept_id}/generate-pdf")
def generate_pdf_for_concept(
    concept_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_medical_user),
):
    """
    Generar (o regenerar) PDF para un concepto de aptitud específico.
    """

    from ..models import FitnessConcept

    concept = (
        db.query(FitnessConcept)
        .filter(FitnessConcept.id == concept_id)
        .first()
    )
    if not concept:
        raise HTTPException(status_code=404, detail="Concepto no encontrado")

    # Generar el PDF (placeholder) y actualizar la URL
    pdf_url = generate_concept_pdf(concept_id=concept_id, db=db)
    if pdf_url:
        concept.informe_pdf_url = pdf_url
        # Ajustar estado (string simple para evitar problemas con enums incompletos)
        concept.estado = "Emitido"
        db.commit()

    # Notificación en segundo plano
    background_tasks.add_task(
        send_concept_notification,
        concept_id=concept_id,
    )

    return {
        "message": "PDF generado",
        "pdf_url": concept.informe_pdf_url,
        "concept_id": concept_id,
    }
