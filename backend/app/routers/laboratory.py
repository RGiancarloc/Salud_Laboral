from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import csv
import io

from .. import crud, schemas, models
from ..database import get_db
from ..dependencies import get_current_lab_user
from ..utils import send_lab_results_notification

router = APIRouter()


@router.post("/samples", response_model=schemas.LabSample)
def create_lab_sample(
    sample: schemas.LabSampleCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_lab_user),
):
    """Registrar nueva muestra de laboratorio"""
    return crud.create_lab_sample(db=db, sample=sample, user_id=current_user.id)


@router.get("/samples", response_model=List[schemas.LabSample])
def get_lab_samples(
    estado: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_lab_user),
):
    """Obtener muestras de laboratorio"""
    return crud.get_lab_samples(db, estado=estado)


@router.post("/results", response_model=schemas.LabResult)
def create_lab_result(
    result: schemas.LabResultCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_lab_user),
):
    """Registrar resultado de laboratorio"""
    db_result = crud.create_lab_result(db=db, result=result, user_id=current_user.id)

    # Notificar en segundo plano
    background_tasks.add_task(
        send_lab_results_notification,
        sample_id=result.muestra_id,
    )

    return db_result


@router.post("/upload-csv")
async def upload_csv_results(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_lab_user),
):
    """Subir resultados desde archivo CSV"""
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Solo se permiten archivos CSV")

    content = await file.read()
    csv_content = io.StringIO(content.decode("utf-8"))

    csv_reader = csv.DictReader(csv_content)
    results: list[schemas.LabResultCreate] = []

    for row in csv_reader:
        # Validar y procesar cada fila
        result = schemas.LabResultCreate(
            muestra_id=int(row["muestra_id"]),
            nombre_examen=row["nombre_examen"],
            resultado=row["resultado"],
            valores_referencia=row.get("valores_referencia", ""),
            estado=row.get("estado", "Normal"),
            observaciones=row.get("observaciones", ""),
        )
        results.append(result)

    # Guardar todos los resultados
    saved_results = []
    for result in results:
        try:
            db_result = crud.create_lab_result(
                db=db,
                result=result,
                user_id=current_user.id,
            )
            saved_results.append(db_result)
        except Exception:
            # Podrías loguear el error si quieres más detalle
            continue

    return {
        "message": f"Procesados {len(saved_results)} de {len(results)} resultados",
        "processed": len(saved_results),
        "failed": len(results) - len(saved_results),
    }
