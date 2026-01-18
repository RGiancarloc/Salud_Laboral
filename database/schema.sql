
-- Tablas de configuración y administración
CREATE TABLE clinica (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL,
    ruc VARCHAR(11) UNIQUE NOT NULL,
    direccion TEXT,
    telefono VARCHAR(20),
    email VARCHAR(100),
    logo_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE roles (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(50) UNIQUE NOT NULL,
    descripcion TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE usuarios (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    dni VARCHAR(8) UNIQUE NOT NULL,
    telefono VARCHAR(20),
    rol_id INTEGER REFERENCES roles(id),
    activo BOOLEAN DEFAULT true,
    ultimo_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tablas de pacientes y empresas
CREATE TABLE empresas (
    id SERIAL PRIMARY KEY,
    ruc VARCHAR(11) UNIQUE NOT NULL,
    razon_social VARCHAR(255) NOT NULL,
    direccion TEXT,
    telefono VARCHAR(20),
    email VARCHAR(100),
    contacto VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE pacientes (
    id SERIAL PRIMARY KEY,
    dni VARCHAR(8) UNIQUE NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    fecha_nacimiento DATE NOT NULL,
    sexo VARCHAR(1) CHECK (sexo IN ('M', 'F')),
    telefono VARCHAR(20),
    email VARCHAR(100),
    direccion TEXT,
    empresa_id INTEGER REFERENCES empresas(id),
    foto_url VARCHAR(255),
    huella_dactilar BYTEA,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tablas de admisiones y citas
CREATE TABLE tipo_examen (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    precio DECIMAL(10, 2),
    duracion_minutos INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE admisiones (
    id SERIAL PRIMARY KEY,
    paciente_id INTEGER REFERENCES pacientes(id),
    empresa_id INTEGER REFERENCES empresas(id),
    usuario_registro_id INTEGER REFERENCES usuarios(id),
    fecha_admision DATE NOT NULL,
    motivo VARCHAR(255),
    estado VARCHAR(20) DEFAULT 'Pendiente' CHECK (estado IN ('Pendiente', 'En Proceso', 'Completado', 'Cancelado')),
    total DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE admision_examenes (
    id SERIAL PRIMARY KEY,
    admision_id INTEGER REFERENCES admisiones(id),
    tipo_examen_id INTEGER REFERENCES tipo_examen(id),
    fecha_programada TIMESTAMP NOT NULL,
    estado VARCHAR(20) DEFAULT 'Programado' CHECK (estado IN ('Programado', 'En Proceso', 'Completado', 'Cancelado')),
    medico_id INTEGER REFERENCES usuarios(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tablas de historia clínica
CREATE TABLE historia_clinica (
    id SERIAL PRIMARY KEY,
    paciente_id INTEGER REFERENCES pacientes(id),
    medico_id INTEGER REFERENCES usuarios(id),
    fecha_consulta DATE NOT NULL,
    motivo_consulta TEXT,
    antecedentes_personales TEXT,
    antecedentes_familiares TEXT,
    antecedentes_laborales TEXT,
    examen_fisico TEXT,
    diagnostico TEXT,
    tratamiento TEXT,
    observaciones TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE historia_clinica_adjuntos (
    id SERIAL PRIMARY KEY,
    historia_clinica_id INTEGER REFERENCES historia_clinica(id),
    nombre_archivo VARCHAR(255) NOT NULL,
    tipo_archivo VARCHAR(50),
    url_archivo VARCHAR(255) NOT NULL,
    descripcion TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tablas de laboratorio
CREATE TABLE laboratorio_muestras (
    id SERIAL PRIMARY KEY,
    admision_examen_id INTEGER REFERENCES admision_examenes(id),
    codigo_muestra VARCHAR(50) UNIQUE NOT NULL,
    fecha_recepcion TIMESTAMP NOT NULL,
    fecha_entrega TIMESTAMP,
    estado VARCHAR(20) DEFAULT 'Recibida' CHECK (estado IN ('Recibida', 'En Proceso', 'Completada', 'Cancelada')),
    usuario_registro_id INTEGER REFERENCES usuarios(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE laboratorio_resultados (
    id SERIAL PRIMARY KEY,
    muestra_id INTEGER REFERENCES laboratorio_muestras(id),
    nombre_examen VARCHAR(100) NOT NULL,
    resultado TEXT,
    valores_referencia TEXT,
    estado VARCHAR(20) DEFAULT 'Normal' CHECK (estado IN ('Normal', 'Anormal', 'Crítico')),
    observaciones TEXT,
    usuario_registro_id INTEGER REFERENCES usuarios(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tablas de conceptos de aptitud
CREATE TABLE conceptos_aptitud (
    id SERIAL PRIMARY KEY,
    admision_id INTEGER REFERENCES admisiones(id),
    medico_id INTEGER REFERENCES usuarios(id),
    concepto VARCHAR(20) NOT NULL CHECK (concepto IN ('Apto', 'No Apto', 'Apto con Restricciones')),
    restricciones TEXT,
    observaciones TEXT,
    fecha_emision DATE NOT NULL,
    firma_digital_url VARCHAR(255),
    estado VARCHAR(20) DEFAULT 'Borrador' CHECK (estado IN ('Borrador', 'Emitido', 'Anulado')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tablas de facturación
CREATE TABLE facturas (
    id SERIAL PRIMARY KEY,
    admision_id INTEGER REFERENCES admisiones(id),
    tipo_comprobante VARCHAR(20) unique not null,
    numero_factura VARCHAR(20) UNIQUE NOT NULL,
    fecha_emision DATE NOT NULL,
    fecha_vencimiento DATE,
    subtotal DECIMAL(10, 2) NOT NULL,
    igv DECIMAL(10, 2) NOT NULL,
    total DECIMAL(10, 2) NOT NULL,
    estado VARCHAR(20) DEFAULT 'Pendiente' CHECK (estado IN ('Pendiente', 'Pagada', 'Vencida', 'Anulada')),
    empresa_id INTEGER REFERENCES empresas(id),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE pagos (
    id SERIAL PRIMARY KEY,
    factura_id INTEGER REFERENCES facturas(id),
    monto DECIMAL(10, 2) NOT NULL,
    fecha_pago TIMESTAMP NOT NULL,
    metodo_pago VARCHAR(50) NOT NULL,
    referencia VARCHAR(100),
    usuario_registro_id INTEGER REFERENCES usuarios(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tablas de inventario
CREATE TABLE categorias_inventario (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE productos_inventario (
    id SERIAL PRIMARY KEY,
    categoria_id INTEGER REFERENCES categorias_inventario(id),
    codigo VARCHAR(50) UNIQUE NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    unidad_medida VARCHAR(20),
    stock_minimo INTEGER DEFAULT 10,
    stock_actual INTEGER DEFAULT 0,
    precio_unitario DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE movimientos_inventario (
    id SERIAL PRIMARY KEY,
    producto_id INTEGER REFERENCES productos_inventario(id),
    tipo_movimiento VARCHAR(20) NOT NULL CHECK (tipo_movimiento IN ('Entrada', 'Salida')),
    cantidad INTEGER NOT NULL,
    motivo VARCHAR(255),
    usuario_registro_id INTEGER REFERENCES usuarios(id),
    fecha_movimiento TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tablas de logs y auditoría
CREATE TABLE logs_sistema (
    id SERIAL PRIMARY KEY,
    usuario_id INTEGER REFERENCES usuarios(id),
    accion VARCHAR(100) NOT NULL,
    tabla_afectada VARCHAR(50),
    registro_id INTEGER,
    detalles TEXT,
    ip_address VARCHAR(45),
    user_agent TEXT,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Índices para optimizar consultas
CREATE INDEX idx_pacientes_dni ON pacientes(dni);
CREATE INDEX idx_admisiones_paciente ON admisiones(paciente_id);
CREATE INDEX idx_admisiones_empresa ON admisiones(empresa_id);
CREATE INDEX idx_admisiones_fecha ON admisiones(fecha_admision);
CREATE INDEX idx_historia_clinica_paciente ON historia_clinica(paciente_id);
CREATE INDEX idx_facturas_admision ON facturas(admision_id);
CREATE INDEX idx_facturas_estado ON facturas(estado);
CREATE INDEX idx_logs_sistema_usuario ON logs_sistema(usuario_id);
CREATE INDEX idx_logs_sistema_fecha ON logs_sistema(fecha_registro);


ALTER TABLE usuarios ADD COLUMN IF NOT EXISTS cmp VARCHAR(20);
ALTER TABLE usuarios ADD COLUMN IF NOT EXISTS firma_url VARCHAR(255);
