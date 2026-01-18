from pydantic import BaseModel, EmailStr
from datetime import datetime, date
from typing import Optional, List
from decimal import Decimal
from enum import Enum

# Enums
class SexoEnum(str, Enum):
    M = "M"
    F = "F"

class EstadoAdmisionEnum(str, Enum):
    Pendiente = "Pendiente"
    En_Proceso = "En Proceso"
    Completado = "Completado"
    Cancelado = "Cancelado"

class ConceptoAptitudEnum(str, Enum):
    Apto = "Apto"
    No_Apto = "No Apto"
    Apto_con_Restricciones = "Apto con Restricciones"

# Schemas base
class UserBase(BaseModel):
    username: str
    email: EmailStr
    nombre: str
    apellido: str
    dni: str
    telefono: Optional[str] = None
    rol_id: int

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    dni: Optional[str] = None
    telefono: Optional[str] = None
    rol_id: Optional[int] = None
    password: Optional[str] = None
    activo: Optional[bool] = None

    class Config:
        from_attributes = True

class User(UserBase):
    id: int
    activo: bool
    created_at: datetime

    class Config:
        from_attributes = True

class PatientBase(BaseModel):
    dni: str
    nombre: str
    apellido: str
    fecha_nacimiento: date
    sexo: SexoEnum
    telefono: Optional[str] = None
    email: Optional[EmailStr] = None
    direccion: Optional[str] = None
    empresa_id: Optional[int] = None

class PatientCreate(PatientBase):
    pass

class Patient(PatientBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class AdmissionBase(BaseModel):
    paciente_id: int
    empresa_id: Optional[int] = None
    fecha_admision: date
    motivo: str

class AdmissionCreate(AdmissionBase):
    examenes: List[int] = []

class Admission(AdmissionBase):
    id: int
    estado: EstadoAdmisionEnum
    total: float
    created_at: datetime

    class Config:
        from_attributes = True

class ClinicalHistoryBase(BaseModel):
    paciente_id: int
    motivo_consulta: str
    antecedentes_personales: Optional[str] = None
    antecedentes_familiares: Optional[str] = None
    antecedentes_laborales: Optional[str] = None
    examen_fisico: Optional[str] = None
    diagnostico: Optional[str] = None
    tratamiento: Optional[str] = None
    observaciones: Optional[str] = None

class ClinicalHistoryCreate(ClinicalHistoryBase):
    pass

class ClinicalHistory(ClinicalHistoryBase):
    id: int
    medico_id: int
    fecha_consulta: date
    created_at: datetime

    class Config:
        from_attributes = True

class LabSampleBase(BaseModel):
    admision_examen_id: int
    codigo_muestra: str
    observaciones: Optional[str] = None

class LabSampleCreate(LabSampleBase):
    pass

class LabSample(LabSampleBase):
    id: int
    estado: str
    fecha_recepcion: datetime
    created_at: datetime

    class Config:
        from_attributes = True

class LabResultBase(BaseModel):
    muestra_id: int
    nombre_examen: str
    resultado: Optional[str] = None
    valores_referencia: Optional[str] = None
    estado: Optional[str] = "Normal"
    observaciones: Optional[str] = None

class LabResultCreate(LabResultBase):
    pass

class LabResult(LabResultBase):
    id: int
    usuario_registro_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class FitnessConceptBase(BaseModel):
    admision_id: int
    concepto: ConceptoAptitudEnum
    restricciones: Optional[str] = None
    observaciones: Optional[str] = None

class FitnessConceptCreate(FitnessConceptBase):
    pass

class FitnessConcept(FitnessConceptBase):
    id: int
    medico_id: int
    fecha_emision: date
    estado: str
    informe_pdf_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# =========================
# FACTURACIÓN (FIX)
# =========================
class InvoiceBase(BaseModel):
    admision_id: int
    tipo_comprobante: str
    numero_factura: str
    fecha_emision: date
    fecha_vencimiento: Optional[date] = None
    subtotal: float
    igv: float
    total: float
    estado: Optional[str] = "Pendiente"
    empresa_id: Optional[int] = None

    # FIX: cliente_id ya NO es requerido (para eliminar el 422)
    cliente_id: Optional[int] = None

    # opcional (si tu frontend lo manda)
    detalle: Optional[str] = None

class InvoiceCreate(InvoiceBase):
    pass

class InvoiceOut(InvoiceBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class PaymentBase(BaseModel):
    factura_id: int
    monto: float
    metodo_pago: str
    referencia: Optional[str] = None

class PaymentCreate(PaymentBase):
    pass

class Payment(PaymentBase):
    id: int
    fecha_pago: datetime
    usuario_registro_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class InventoryProductBase(BaseModel):
    categoria_id: Optional[int] = None
    codigo: str
    nombre: str
    descripcion: Optional[str] = None
    unidad_medida: Optional[str] = None
    stock_minimo: int = 10
    precio_unitario: float

class InventoryProductCreate(InventoryProductBase):
    pass

class InventoryProduct(InventoryProductBase):
    id: int
    stock_actual: int
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    rol: Optional[str] = None

class TipoExamenOut(BaseModel):
    id: int
    nombre: str
    descripcion: Optional[str] = None
    precio: Optional[Decimal] = None
    duracion_minutos: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True

class TipoExamenCreate(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    precio: Optional[Decimal] = None
    duracion_minutos: Optional[int] = None
