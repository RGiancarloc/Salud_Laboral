from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import date
from pydantic import BaseModel
from typing import Optional

from ..database import get_db
from .. import models
from ..dependencies import get_current_user  # ajusta si tu proyecto usa otro nombre

router = APIRouter(
    prefix="/billing",
    tags=["Facturación"],
)

# ---------------------------------------------------------
# Input robusto: acepta payloads viejos y nuevos
#  - Tu frontend actual manda tipo_comprobante, numero_factura, etc.
#  - Si algún frontend manda tipo/serie/numero, también lo soportamos.
#  - NO requerimos cliente_id (porque tu BD facturas no lo tiene).
# ---------------------------------------------------------
class InvoiceIn(BaseModel):
    admision_id: int

    # Nuevo (recomendado)
    tipo_comprobante: Optional[str] = None
    numero_factura: Optional[str] = None

    # Viejo / alternativo (compatibilidad)
    tipo: Optional[str] = None
    serie: Optional[str] = None
    numero: Optional[int] = None

    fecha_emision: date
    fecha_vencimiento: Optional[date] = None

    subtotal: float
    igv: float
    total: float

    estado: Optional[str] = "Pendiente"
    empresa_id: Optional[int] = None

    # extras que a veces manda el frontend
    detalle: Optional[str] = None
    cliente_id: Optional[int] = None  # no se guarda (solo compat)

def _build_numero_factura(data: InvoiceIn) -> str:
    # Si ya vino armado, úsalo
    if data.numero_factura:
        return data.numero_factura.strip()

    # Si vino tipo/serie/numero, lo armamos: B001-000001
    serie = (data.serie or "B001").strip()
    correl = int(data.numero or 1)
    return f"{serie}-{correl:06d}"

def _build_tipo_comprobante(data: InvoiceIn) -> str:
    # Prioriza tipo_comprobante, si no usa tipo
    t = (data.tipo_comprobante or data.tipo or "").strip().upper()
    if t not in ("BOLETA", "FACTURA"):
        # default razonable
        t = "BOLETA"
    return t

@router.post("/invoices", status_code=201)
def create_invoice(payload: InvoiceIn, db: Session = Depends(get_db), user=Depends(get_current_user)):
    # 1) validar admisión existe
    adm = db.query(models.Admission).filter(models.Admission.id == payload.admision_id).first()
    if not adm:
        raise HTTPException(status_code=404, detail="Admisión no encontrada")

    # 2) armar campos finales
    tipo_comp = _build_tipo_comprobante(payload)
    num_fact = _build_numero_factura(payload)

    # 3) crear factura (SOLO columnas que existen en tu schema.sql facturas)
    inv = models.Invoice(
        admision_id=payload.admision_id,
        tipo_comprobante=tipo_comp,
        numero_factura=num_fact,
        fecha_emision=payload.fecha_emision,
        fecha_vencimiento=payload.fecha_vencimiento,
        subtotal=payload.subtotal,
        igv=payload.igv,
        total=payload.total,
        estado=payload.estado or "Pendiente",
        empresa_id=payload.empresa_id or adm.empresa_id,
    )

    try:
        db.add(inv)
        db.commit()
        db.refresh(inv)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"No se pudo crear factura: {e}")

    return {
        "id": inv.id,
        "admision_id": inv.admision_id,
        "tipo_comprobante": inv.tipo_comprobante,
        "numero_factura": inv.numero_factura,
        "fecha_emision": str(inv.fecha_emision),
        "fecha_vencimiento": str(inv.fecha_vencimiento) if inv.fecha_vencimiento else None,
        "subtotal": inv.subtotal,
        "igv": inv.igv,
        "total": inv.total,
        "estado": inv.estado,
        "empresa_id": inv.empresa_id,
    }


@router.get("/invoices")
def list_invoices(db: Session = Depends(get_db), user=Depends(get_current_user)):
    items = db.query(models.Invoice).order_by(models.Invoice.id.desc()).limit(200).all()
    return [
        {
            "id": x.id,
            "admision_id": x.admision_id,
            "tipo_comprobante": x.tipo_comprobante,
            "numero_factura": x.numero_factura,
            "fecha_emision": str(x.fecha_emision),
            "fecha_vencimiento": str(x.fecha_vencimiento) if x.fecha_vencimiento else None,
            "subtotal": x.subtotal,
            "igv": x.igv,
            "total": x.total,
            "estado": x.estado,
            "empresa_id": x.empresa_id,
        }
        for x in items
    ]
