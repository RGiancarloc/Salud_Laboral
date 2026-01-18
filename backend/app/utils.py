import logging
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)


def send_admission_confirmation(
    admission_id: int | None = None,
    patient_email: str | None = None,
    admission_date: datetime | None = None,
    *args,
    **kwargs,
):
    """
    Función auxiliar del backend para enviar la confirmación de admisión.
    Ahora mismo es un placeholder: solo escribe en el log.

    Más adelante puedes:
      - Integrar scripts/send_notifications.py
      - Llamar a un workflow de n8n
      - Usar un servicio de correo real
    """
    logger.info(
        f"[ADMISION CONFIRMATION] admision_id={admission_id}, "
        f"email={patient_email}, fecha={admission_date}, "
        f"args={args}, kwargs={kwargs}"
    )


def send_lab_results_notification(
    *args,
    **kwargs,
):
    """
    Función auxiliar para notificar resultados de laboratorio.
    Placeholder: solo escribe en el log.
    """
    logger.info(f"[LAB RESULTS NOTIFICATION] args={args}, kwargs={kwargs}")


def generate_concept_pdf(
    concept_id: int,
    db=None,
    output_dir: Optional[str] = None,
    *args,
    **kwargs,
) -> str:
    """
    Genera (o simula generar) el PDF de un concepto de aptitud.

    Por ahora:
      - Solo construye una URL ficticia basada en el ID
      - Puedes conectar esto luego con scripts/generate_pdf.py
    """
    if output_dir is None:
        output_dir = "/reports"

    pdf_url = f"{output_dir}/concepto-{concept_id}.pdf"
    logger.info(
        f"[GENERATE CONCEPT PDF] concept_id={concept_id}, pdf_url={pdf_url}, "
        f"args={args}, kwargs={kwargs}"
    )
    return pdf_url


def send_concept_notification(
    concept_id: int,
    *args,
    **kwargs,
):
    """
    Notificación asociada a un concepto de aptitud.
    Placeholder: solo escribe en el log.
    """
    logger.info(
        f"[CONCEPT NOTIFICATION] concept_id={concept_id}, "
        f"args={args}, kwargs={kwargs}"
    )
