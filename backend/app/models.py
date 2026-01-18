from .database import Base
from sqlalchemy import Column, Integer, String, Boolean, Numeric, DateTime, Float, Text, ForeignKey, JSON, Date, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

class Role(Base):
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(50), unique=True, nullable=False)
    descripcion = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    usuarios = relationship("User", back_populates="rol")

class User(Base):
    __tablename__ = "usuarios"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    dni = Column(String(8), unique=True, nullable=False)
    telefono = Column(String(20))
    rol_id = Column(Integer, ForeignKey("roles.id"))
    activo = Column(Boolean, default=True)
    ultimo_login = Column(DateTime(timezone=True))
    cmp = Column(String(20))  # Para médicos
    firma_url = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    rol = relationship("Role", back_populates="usuarios")
    admisiones_registradas = relationship("Admission", foreign_keys="Admission.usuario_registro_id")
    historias_clinicas = relationship("ClinicalHistory", back_populates="medico")
    conceptos_aptitud = relationship("FitnessConcept", back_populates="medico")

class Company(Base):
    __tablename__ = "empresas"
    
    id = Column(Integer, primary_key=True, index=True)
    ruc = Column(String(11), unique=True, nullable=False)
    razon_social = Column(String(255), nullable=False)
    direccion = Column(Text)
    telefono = Column(String(20))
    email = Column(String(100))
    contacto = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    pacientes = relationship("Patient", back_populates="empresa")
    admisiones = relationship("Admission", back_populates="empresa")
    facturas = relationship("Invoice", back_populates="empresa")

class Patient(Base):
    __tablename__ = "pacientes"
    
    id = Column(Integer, primary_key=True, index=True)
    dni = Column(String(8), unique=True, nullable=False)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    fecha_nacimiento = Column(Date, nullable=False)
    sexo = Column(String(1), CheckConstraint("sexo IN ('M', 'F')"))
    telefono = Column(String(20))
    email = Column(String(100))
    direccion = Column(Text)
    empresa_id = Column(Integer, ForeignKey("empresas.id"))
    foto_url = Column(String(255))
    huella_dactilar = Column(Text)  # Hash de huella
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    empresa = relationship("Company", back_populates="pacientes")
    admisiones = relationship("Admission", back_populates="paciente")
    historias_clinicas = relationship("ClinicalHistory", back_populates="paciente")

class ExamType(Base):
    __tablename__ = "tipo_examen"
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text)
    precio = Column(Float(10, 2))
    duracion_minutos = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Admission(Base):
    __tablename__ = "admisiones"
    
    id = Column(Integer, primary_key=True, index=True)
    paciente_id = Column(Integer, ForeignKey("pacientes.id"), nullable=False)
    empresa_id = Column(Integer, ForeignKey("empresas.id"))
    usuario_registro_id = Column(Integer, ForeignKey("usuarios.id"))
    fecha_admision = Column(Date, nullable=False)
    motivo = Column(String(255))
    estado = Column(String(20), default='Pendiente')
    total = Column(Float(10, 2), default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Constraints a nivel de tabla (DEBE estar aquí)
    __table_args__ = (
        CheckConstraint("estado IN ('Pendiente', 'En Proceso', 'Completado', 'Cancelado')"),
    )
    
    paciente = relationship("Patient", back_populates="admisiones")
    empresa = relationship("Company", back_populates="admisiones")
    usuario_registro = relationship("User", foreign_keys=[usuario_registro_id])
    admision_examenes = relationship("AdmissionExam", back_populates="admision")
    facturas = relationship("Invoice", back_populates="admision")
    conceptos_aptitud = relationship("FitnessConcept", back_populates="admision")

class AdmissionExam(Base):
    __tablename__ = "admision_examenes"
    
    id = Column(Integer, primary_key=True, index=True)
    admision_id = Column(Integer, ForeignKey("admisiones.id"), nullable=False)
    tipo_examen_id = Column(Integer, ForeignKey("tipo_examen.id"), nullable=False)
    fecha_programada = Column(DateTime, nullable=False)
    estado = Column(String(20), default='Programado')
    medico_id = Column(Integer, ForeignKey("usuarios.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Constraints a nivel de tabla (DEBE estar aquí, no dentro de Column)
    __table_args__ = (
        CheckConstraint("estado IN ('Programado', 'En Proceso', 'Completado', 'Cancelado')"),
    )
    
    admision = relationship("Admission", back_populates="admision_examenes")
    tipo_examen = relationship("ExamType")
    medico = relationship("User")
    muestras_laboratorio = relationship("LabSample", back_populates="admision_examen")

class ClinicalHistory(Base):
    __tablename__ = "historia_clinica"
    
    id = Column(Integer, primary_key=True, index=True)
    paciente_id = Column(Integer, ForeignKey("pacientes.id"), nullable=False)
    medico_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    fecha_consulta = Column(Date, nullable=False)
    motivo_consulta = Column(Text)
    antecedentes_personales = Column(Text)
    antecedentes_familiares = Column(Text)
    antecedentes_laborales = Column(Text)
    examen_fisico = Column(Text)
    diagnostico = Column(Text)
    tratamiento = Column(Text)
    observaciones = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    paciente = relationship("Patient", back_populates="historias_clinicas")
    medico = relationship("User", back_populates="historias_clinicas")
    adjuntos = relationship("ClinicalHistoryAttachment", back_populates="historia_clinica")
    resultados_examen = relationship("ExamResult", back_populates="historia_clinica")

class ClinicalHistoryAttachment(Base):
    __tablename__ = "historia_clinica_adjuntos"
    
    id = Column(Integer, primary_key=True, index=True)
    historia_clinica_id = Column(Integer, ForeignKey("historia_clinica.id"), nullable=False)
    nombre_archivo = Column(String(255), nullable=False)
    tipo_archivo = Column(String(50))
    url_archivo = Column(String(255), nullable=False)
    descripcion = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    historia_clinica = relationship("ClinicalHistory", back_populates="adjuntos")

class LabSample(Base):
    __tablename__ = "laboratorio_muestras"
    
    id = Column(Integer, primary_key=True, index=True)
    admision_examen_id = Column(Integer, ForeignKey("admision_examenes.id"))
    codigo_muestra = Column(String(50), unique=True, nullable=False)
    fecha_recepcion = Column(DateTime, nullable=False)
    fecha_entrega = Column(DateTime)
    estado = Column(String(20), default='Recibida')
    usuario_registro_id = Column(Integer, ForeignKey("usuarios.id"))
    observaciones = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Constraints a nivel de tabla
    __table_args__ = (
        CheckConstraint("estado IN ('Recibida', 'En Proceso', 'Completada', 'Cancelada')"),
    )
    
    admision_examen = relationship("AdmissionExam", back_populates="muestras_laboratorio")
    usuario_registro = relationship("User")
    resultados = relationship("LabResult", back_populates="muestra")

class LabResult(Base):
    __tablename__ = "laboratorio_resultados"
    
    id = Column(Integer, primary_key=True, index=True)
    muestra_id = Column(Integer, ForeignKey("laboratorio_muestras.id"), nullable=False)
    nombre_examen = Column(String(100), nullable=False)
    resultado = Column(Text)
    valores_referencia = Column(Text)
    estado = Column(String(20), default='Normal')
    observaciones = Column(Text)
    usuario_registro_id = Column(Integer, ForeignKey("usuarios.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Constraints a nivel de tabla
    __table_args__ = (
        CheckConstraint("estado IN ('Normal', 'Anormal', 'Crítico')"),
    )
    
    muestra = relationship("LabSample", back_populates="resultados")
    usuario_registro = relationship("User")

class ExamResult(Base):
    __tablename__ = "resultados_examen"
    
    id = Column(Integer, primary_key=True, index=True)
    historia_clinica_id = Column(Integer, ForeignKey("historia_clinica.id"), nullable=False)
    tipo_examen_id = Column(Integer, ForeignKey("tipo_examen.id"), nullable=False)
    medico_id = Column(Integer, ForeignKey("usuarios.id"))
    fecha_realizacion = Column(DateTime, nullable=False, server_default=func.now())
    resultado = Column(JSON, nullable=False)
    conclusiones = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    historia_clinica = relationship("ClinicalHistory", back_populates="resultados_examen")
    tipo_examen = relationship("ExamType")
    medico = relationship("User")

class FitnessConcept(Base):
    __tablename__ = "conceptos_aptitud"
    
    id = Column(Integer, primary_key=True, index=True)
    admision_id = Column(Integer, ForeignKey("admisiones.id"), nullable=False)
    medico_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    concepto = Column(String(20), nullable=False)
    restricciones = Column(Text)
    observaciones = Column(Text)
    fecha_emision = Column(Date, nullable=False)
    informe_pdf_url = Column(String(255))
    estado = Column(String(20), default='Borrador')
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Constraints a nivel de tabla (ambos en una tupla)
    __table_args__ = (
        CheckConstraint("concepto IN ('Apto', 'No Apto', 'Apto con Restricciones')"),
        CheckConstraint("estado IN ('Borrador', 'Emitido', 'Anulado')"),
    )
    
    admision = relationship("Admission", back_populates="conceptos_aptitud")
    medico = relationship("User", back_populates="conceptos_aptitud")



class Invoice(Base):
    __tablename__ = "facturas"

    id = Column(Integer, primary_key=True, index=True)
    admision_id = Column(Integer, ForeignKey("admisiones.id"), nullable=False)

    tipo_comprobante = Column(String(20), nullable=False)
    numero_factura = Column(String(20), nullable=False, unique=True)

    fecha_emision = Column(Date, nullable=False)
    fecha_vencimiento = Column(Date)

    subtotal = Column(Float(10, 2), nullable=False)
    igv = Column(Float(10, 2), nullable=False)
    total = Column(Float(10, 2), nullable=False)

    estado = Column(String(20), default="Pendiente")

    empresa_id = Column(Integer, ForeignKey("empresas.id"))

    # FIX: cliente_id existe en BD y permite que backend lo setee automáticamente
    cliente_id = Column(Integer, ForeignKey("pacientes.id"), nullable=True)

    # (Opcional) si quieres guardar el detalle en BD:
    # detalle = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    __table_args__ = (
        CheckConstraint("tipo_comprobante IN ('BOLETA', 'FACTURA')"),
        CheckConstraint("estado IN ('Pendiente', 'Pagada', 'Vencida', 'Anulada')"),
    )

    admision = relationship("Admission", back_populates="facturas")
    empresa = relationship("Company", back_populates="facturas")
    cliente = relationship("Patient")
    pagos = relationship("Payment", back_populates="factura")



class Payment(Base):
    __tablename__ = "pagos"
    
    id = Column(Integer, primary_key=True, index=True)
    factura_id = Column(Integer, ForeignKey("facturas.id"), nullable=False)
    monto = Column(Float(10, 2), nullable=False)
    fecha_pago = Column(DateTime, nullable=False, server_default=func.now())
    metodo_pago = Column(String(50), nullable=False)
    referencia = Column(String(100))
    usuario_registro_id = Column(Integer, ForeignKey("usuarios.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    factura = relationship("Invoice", back_populates="pagos")
    usuario_registro = relationship("User")

class InventoryCategory(Base):
    __tablename__ = "categorias_inventario"
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class InventoryProduct(Base):
    __tablename__ = "productos_inventario"
    
    id = Column(Integer, primary_key=True, index=True)
    categoria_id = Column(Integer, ForeignKey("categorias_inventario.id"))
    codigo = Column(String(50), unique=True, nullable=False)
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text)
    unidad_medida = Column(String(20))
    stock_minimo = Column(Integer, default=10)
    stock_actual = Column(Integer, default=0)
    precio_unitario = Column(Float(10, 2))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    categoria = relationship("InventoryCategory")
    movimientos = relationship("InventoryMovement", back_populates="producto")

class InventoryMovement(Base):
    __tablename__ = "movimientos_inventario"
    
    id = Column(Integer, primary_key=True, index=True)
    producto_id = Column(Integer, ForeignKey("productos_inventario.id"), nullable=False)
    tipo_movimiento = Column(String(20), nullable=False)
    cantidad = Column(Integer, nullable=False)
    motivo = Column(String(255))
    usuario_registro_id = Column(Integer, ForeignKey("usuarios.id"))
    fecha_movimiento = Column(DateTime, server_default=func.now())
    
    # Constraint a nivel de tabla
    __table_args__ = (
        CheckConstraint("tipo_movimiento IN ('Entrada', 'Salida')"),
    )
    
    producto = relationship("InventoryProduct", back_populates="movimientos")
    usuario_registro = relationship("User")


class ServiceLogistics(Base):
    __tablename__ = "logistica_servicios"
    
    id = Column(Integer, primary_key=True, index=True)
    admision_examen_id = Column(Integer, ForeignKey("admision_examenes.id"), unique=True)
    estado = Column(String(50), nullable=False, default='Pendiente')
    ubicacion_actual = Column(String(100))
    fecha_actualizacion = Column(DateTime(timezone=True), server_default=func.now())
    usuario_actualizacion_id = Column(Integer, ForeignKey("usuarios.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Constraint a nivel de tabla
    __table_args__ = (
        CheckConstraint("estado IN ('Pendiente', 'Muestra Recibida', 'En Camino a Lab', 'En Proceso en Lab', 'Informe en Revisión', 'Completado', 'Cancelado')"),
    )
    
    admision_examen = relationship("AdmissionExam")
    usuario_actualizacion = relationship("User")
    

class SystemLog(Base):
    __tablename__ = "logs_sistema"
    
    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))
    accion = Column(String(100), nullable=False)
    tabla_afectada = Column(String(50))
    registro_id = Column(Integer)
    detalles = Column(Text)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    fecha_registro = Column(DateTime(timezone=True), server_default=func.now())
    
    usuario = relationship("User")

class CashLog(Base):
    __tablename__ = "logs_caja"
    
    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))
    fecha_apertura = Column(DateTime)
    fecha_cierre = Column(DateTime)
    monto_inicial = Column(Float(10, 2))
    monto_final_esperado = Column(Float(10, 2))
    monto_final_real = Column(Float(10, 2))
    diferencia = Column(Float(10, 2))
    observaciones = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    usuario = relationship("User")

