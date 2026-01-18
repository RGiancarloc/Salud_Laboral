from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional, List
import logging
from datetime import datetime, date
from . import models, schemas
from .security import get_password_hash, verify_password

logger = logging.getLogger(__name__)

# CRUD para Usuarios
def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_user_by_dni(db: Session, dni: str):
    return db.query(models.User).filter(models.User.dni == dni).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        password_hash=hashed_password,
        nombre=user.nombre,
        apellido=user.apellido,
        dni=user.dni,
        telefono=user.telefono,
        rol_id=user.rol_id
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# CRUD para Pacientes
def get_patient(db: Session, patient_id: int):
    return db.query(models.Patient).filter(models.Patient.id == patient_id).first()

def get_patient_by_dni(db: Session, dni: str):
    return db.query(models.Patient).filter(models.Patient.dni == dni).first()

def get_patients(db: Session, skip: int = 0, limit: int = 100, empresa_id: Optional[int] = None):
    query = db.query(models.Patient)
    if empresa_id:
        query = query.filter(models.Patient.empresa_id == empresa_id)
    return query.offset(skip).limit(limit).all()

def create_patient(db: Session, patient: schemas.PatientCreate, user_id: int):
    db_patient = models.Patient(**patient.dict())
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    
    # Registrar en logs
    log_entry = models.SystemLog(
        usuario_id=user_id,
        accion="CREACIÓN",
        tabla_afectada="pacientes",
        registro_id=db_patient.id,
        detalles=f"Creó paciente: {db_patient.nombre} {db_patient.apellido} (DNI: {db_patient.dni})"
    )
    db.add(log_entry)
    db.commit()
    
    return db_patient

def update_patient(db: Session, patient_id: int, patient_update: schemas.PatientCreate):
    db_patient = get_patient(db, patient_id)
    if db_patient:
        for key, value in patient_update.dict().items():
            setattr(db_patient, key, value)
        db.commit()
        db.refresh(db_patient)
    return db_patient

def get_patient_admissions(db: Session, patient_id: int):
    return db.query(models.Admission).filter(models.Admission.paciente_id == patient_id).all()

# CRUD para Admisiones
def create_admission(db: Session, admission: schemas.AdmissionCreate, user_id: int):
    # Calcular total basado en exámenes
    examenes = db.query(models.ExamType).filter(
        models.ExamType.id.in_(admission.examenes)
    ).all()
    
    total = sum(examen.precio for examen in examenes) if examenes else 0
    
    # Crear admisión
    db_admission = models.Admission(
        paciente_id=admission.paciente_id,
        empresa_id=admission.empresa_id,
        usuario_registro_id=user_id,
        fecha_admision=admission.fecha_admision,
        motivo=admission.motivo,
        total=total
    )
    db.add(db_admission)
    db.commit()
    db.refresh(db_admission)
    
    # Crear exámenes asociados
    for examen_id in admission.examenes:
        db_admission_exam = models.AdmissionExam(
            admision_id=db_admission.id,
            tipo_examen_id=examen_id,
            fecha_programada=admission.fecha_admision
        )
        db.add(db_admission_exam)
    
    db.commit()
    
    # Registrar en logs
    log_entry = models.SystemLog(
        usuario_id=user_id,
        accion="CREACIÓN",
        tabla_afectada="admisiones",
        registro_id=db_admission.id,
        detalles=f"Creó admisión para paciente ID: {admission.paciente_id}"
    )
    db.add(log_entry)
    db.commit()
    
    return db_admission

def get_admissions(db: Session, skip: int = 0, limit: int = 100, estado: Optional[str] = None):
    query = db.query(models.Admission)
    if estado:
        query = query.filter(models.Admission.estado == estado)
    return query.offset(skip).limit(limit).all()

# CRUD para Historia Clínica
def create_clinical_history(db: Session, clinical_history: schemas.ClinicalHistoryCreate, medico_id: int):
    db_history = models.ClinicalHistory(
        **clinical_history.dict(),
        medico_id=medico_id,
        fecha_consulta=date.today()
    )
    db.add(db_history)
    db.commit()
    db.refresh(db_history)
    return db_history

def get_clinical_history_by_patient(db: Session, patient_id: int):
    return db.query(models.ClinicalHistory).filter(
        models.ClinicalHistory.paciente_id == patient_id
    ).order_by(models.ClinicalHistory.fecha_consulta.desc()).all()

# CRUD para Laboratorio
def create_lab_sample(db: Session, sample: schemas.LabSampleCreate, user_id: int):
    db_sample = models.LabSample(
        **sample.dict(),
        usuario_registro_id=user_id,
        fecha_recepcion=datetime.now()
    )
    db.add(db_sample)
    db.commit()
    db.refresh(db_sample)
    return db_sample

def get_lab_samples(db: Session, estado: Optional[str] = None):
    query = db.query(models.LabSample)
    if estado:
        query = query.filter(models.LabSample.estado == estado)
    return query.order_by(models.LabSample.fecha_recepcion.desc()).all()

def create_lab_result(db: Session, result: schemas.LabResultCreate, user_id: int):
    db_result = models.LabResult(
        **result.dict(),
        usuario_registro_id=user_id
    )
    db.add(db_result)
    
    # Actualizar estado de la muestra
    sample = db.query(models.LabSample).filter(
        models.LabSample.id == result.muestra_id
    ).first()
    if sample:
        sample.estado = "Completada"
        sample.fecha_entrega = datetime.now()
    
    db.commit()
    db.refresh(db_result)
    return db_result


# CRUD para Concepto de Aptitud
def create_fitness_concept(db: Session, concept: schemas.FitnessConceptCreate, medico_id: int):
    db_concept = models.FitnessConcept(
        **concept.dict(),
        medico_id=medico_id,
        fecha_emision=date.today()
    )
    db.add(db_concept)
    db.commit()
    db.refresh(db_concept)
    return db_concept

# CRUD para Facturación
def create_invoice(db: Session, invoice: schemas.InvoiceCreate, user_id: int):
    db_invoice = models.Invoice(**invoice.dict())
    db.add(db_invoice)
    db.commit()
    db.refresh(db_invoice)
    return db_invoice

def create_payment(db: Session, payment: schemas.PaymentCreate, user_id: int):
    db_payment = models.Payment(
        **payment.dict(),
        usuario_registro_id=user_id
    )
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    return db_payment