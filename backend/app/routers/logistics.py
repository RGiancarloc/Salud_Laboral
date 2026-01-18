from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from .. import models
from ..database import get_db
from ..dependencies import get_current_active_user

router = APIRouter(
    prefix="/logistics",
    tags=["Logística de Servicios"],
)


@router.get("/service-status/{admission_id}")
def get_service_status(
    admission_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
) -> Dict[str, Any]:
    """
    Devuelve el estado logístico de todos los exámenes asociados
    a una admisión (admission_id).

    Estructura de respuesta:
    {
        "admission_id": int,
        "patient_name": str,
        "company": str | None,
        "logistics": [
            {
                "exam_id": int,
                "exam_type": str,
                "scheduled_date": datetime,
                "status": str,
                "location": str,
                "last_update": datetime | None
            },
            ...
        ]
    }
    """

    # Buscar la admisión
    admission = (
        db.query(models.Admission)
        .filter(models.Admission.id == admission_id)
        .first()
    )
    if not admission:
        raise HTTPException(status_code=404, detail="Admisión no encontrada")

    # Obtener exámenes asociados a la admisión
    exams = (
        db.query(models.AdmissionExam)
        .filter(models.AdmissionExam.admision_id == admission_id)
        .all()
    )

    logistics_info: List[Dict[str, Any]] = []

    for exam in exams:
        logistics = (
            db.query(models.ServiceLogistics)
            .filter(models.ServiceLogistics.admision_examen_id == exam.id)
            .first()
        )

        logistics_info.append(
            {
                "exam_id": exam.id,
                "exam_type": exam.tipo_examen.nombre if exam.tipo_examen else "N/A",
                "scheduled_date": exam.fecha_programada,
                "status": logistics.estado if logistics else "Pendiente",
                "location": logistics.ubicacion_actual if logistics else "No asignado",
                "last_update": logistics.fecha_actualizacion if logistics else None,
            }
        )

    return {
        "admission_id": admission.id,
        "patient_name": f"{admission.paciente.nombre} {admission.paciente.apellido}",
        "company": admission.empresa.razon_social
        if admission.empresa
        else "N/A",
        "logistics": logistics_info,
    }
