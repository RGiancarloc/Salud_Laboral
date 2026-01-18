-- Datos de ejemplo para el Sistema de Salud Laboral
-- Inserción de datos iniciales

-- 1. Configuración de la clínica
INSERT INTO clinica (nombre, ruc, direccion, telefono, email, logo_url)
VALUES (
    'Clínica Ocupacional Integral S.A.C.',
    '20123456789',
    'Av. Javier Prado Este 123, San Isidro, Lima',
    '01-2345678',
    'info@clinicaocupacional.com',
    '/static/logo.png'
) ON CONFLICT DO NOTHING;

-- 2. Roles del sistema
INSERT INTO roles (nombre, descripcion) VALUES
('Administrador del Sistema', 'Acceso completo a todos los módulos y configuraciones'),
('Médico Ocupacional', 'Acceso a historia clínica, exámenes y concepto de aptitud'),
('Personal de Admisiones', 'Registro de pacientes, admisiones y facturación inicial'),
('Personal de Laboratorio', 'Gestión de muestras y resultados de laboratorio'),
('Tesorería', 'Gestión de pagos y reportes financieros'),
('Inventario', 'Gestión de insumos y materiales')
ON CONFLICT DO NOTHING;

-- 3. Usuarios de ejemplo
INSERT INTO usuarios (username, email, password_hash, nombre, apellido, dni, telefono, rol_id, activo) VALUES
('admin', 'admin@clinica.com', '$2b$12$9Xvw.XsoKSGTiYUwsnnEDuKb5bzLYJXBZZ1YO5nE0G4DPfswShr8.', 'Juan', 'Pérez', '12345678', '999888777', 1, true),
('medico1', 'dr.garcia@clinica.com', '$2b$12$OZwHWFQtHnND2MSY7gpbLeLCXFB89J3RX2rOB7W74XzG2aR6rzdoC', 'Carlos', 'García', '23456789', '999777666', 2, true),
('admisiones1', 'admisiones@clinica.com', '$2b$12$TEVtc3tAt683hr5wOMV/YeIOvlvRwEy0cSH6ZbwjlWax0BEfuxgPG', 'Ana', 'López', '34567890', '999666555', 3, true),
('lab1', 'laboratorio@clinica.com', '$2b$12$dNZ81uT2FZY9ANo3l9bktu0Nw4Z0ae1ybI.TTd7ShVERSWhICORjK', 'Luis', 'Martínez', '45678901', '999555444', 4, true)
ON CONFLICT DO NOTHING;

-- 4. Empresas de ejemplo
INSERT INTO empresas (ruc, razon_social, direccion, telefono, email, contacto) VALUES
('20100123456', 'Constructora Andina S.A.', 'Av. República de Panamá 3456, Surco', '01-3456789', 'rrhh@constructora-andina.com', 'Sr. Roberto Mendoza'),
('20100789456', 'Minera Los Andes S.A.C.', 'Av. Javier Prado Oeste 789, San Isidro', '01-4567890', 'talento@minera-andes.com', 'Ing. Patricia Rojas'),
('20100987456', 'Industrias Alimentarias Perú S.A.', 'Calle Las Begonias 123, Lima', '01-5678901', 'rrhh@industrias-peru.com', 'Lic. Miguel Torres')
ON CONFLICT DO NOTHING;

-- 5. Pacientes de ejemplo
INSERT INTO pacientes (dni, nombre, apellido, fecha_nacimiento, sexo, telefono, email, direccion, empresa_id) VALUES
('76543210', 'María Elena', 'Rodríguez López', '1985-06-15', 'F', '987654321', 'maria.rodriguez@email.com', 'Calle Los Pinos 123, Miraflores', 1),
('87654321', 'José Antonio', 'Gómez Pérez', '1978-03-22', 'M', '987123456', 'jose.gomez@email.com', 'Av. Arequipa 456, Lince', 1),
('98765432', 'Carmen Rosa', 'Torres García', '1990-11-08', 'F', '987234567', 'carmen.torres@email.com', 'Jr. Huancavelica 789, Cercado', 2),
('09876543', 'Raúl Fernando', 'Silva Mendoza', '1982-09-30', 'M', '987345678', 'raul.silva@email.com', 'Av. Brasil 234, Breña', 3)
ON CONFLICT DO NOTHING;

-- 6. Tipos de examen
INSERT INTO tipo_examen (nombre, descripcion, precio, duracion_minutos) VALUES
('Examen Médico Ocupacional Completo', 'Evaluación médica completa incluyendo optometría, audiometría, laboratorio', 250.00, 120),
('Audiometría', 'Evaluación de capacidad auditiva', 80.00, 30),
('Optometría', 'Evaluación de agudeza visual', 70.00, 30),
('Espirometría', 'Evaluación de capacidad pulmonar', 90.00, 45),
('Laboratorio Clínico Completo', 'Hemograma completo, perfil lipídico, glicemia, etc.', 120.00, 60),
('Radiografía de Tórax', 'Radiografía PA y lateral', 100.00, 20),
('Evaluación Psicológica', 'Evaluación de aptitud psicológica para el trabajo', 150.00, 60)
ON CONFLICT DO NOTHING;

-- 7. Categorías de inventario
INSERT INTO categorias_inventario (nombre, descripcion) VALUES
('Medicamentos', 'Medicamentos de uso común en consulta'),
('Material de Laboratorio', 'Insumos para análisis de laboratorio'),
('Equipos de Protección Personal', 'EPP para personal médico'),
('Material de Curación', 'Vendas, gasas, algodón, etc.'),
('Reactivos', 'Reactivos para análisis clínicos')
ON CONFLICT DO NOTHING;

-- 8. Productos de inventario
INSERT INTO productos_inventario (categoria_id, codigo, nombre, descripcion, unidad_medida, stock_minimo, stock_actual, precio_unitario) VALUES
(1, 'MED-001', 'Paracetamol 500mg', 'Analgésico y antipirético', 'caja x 100 tab', 10, 25, 15.50),
(1, 'MED-002', 'Ibuprofeno 400mg', 'Antiinflamatorio no esteroideo', 'caja x 50 tab', 5, 12, 18.75),
(2, 'LAB-001', 'Tubos Vacutainer', 'Tubos para extracción de sangre', 'caja x 100 unid', 20, 45, 85.00),
(2, 'LAB-002', 'Guantes de Látex', 'Guantes desechables tamaño M', 'caja x 100 par', 30, 68, 25.50),
(3, 'EPP-001', 'Mascarillas N95', 'Mascarillas de protección respiratoria', 'caja x 50 unid', 50, 120, 120.00),
(4, 'CUR-001', 'Gasas Estériles', 'Gasas 10x10 cm estériles', 'paq x 100 unid', 40, 85, 45.25),
(5, 'REA-001', 'Reactivo para Glucosa', 'Reactivo enzimático para medición de glucosa', 'kit x 100 tests', 5, 8, 350.00)
ON CONFLICT DO NOTHING;

-- 9. Movimientos iniciales de inventario
INSERT INTO movimientos_inventario (producto_id, tipo_movimiento, cantidad, motivo, usuario_registro_id) VALUES
(1, 'Entrada', 30, 'Compra inicial', 1),
(2, 'Entrada', 20, 'Compra inicial', 1),
(3, 'Entrada', 50, 'Compra inicial', 1),
(4, 'Entrada', 80, 'Compra inicial', 1),
(5, 'Entrada', 150, 'Compra inicial', 1),
(6, 'Entrada', 100, 'Compra inicial', 1),
(7, 'Entrada', 10, 'Compra inicial', 1)
ON CONFLICT DO NOTHING;

-- 10. Admisiones de ejemplo
INSERT INTO admisiones (paciente_id, empresa_id, usuario_registro_id, fecha_admision, motivo, estado, total) VALUES
(1, 1, 3, '2024-01-15', 'Examen pre-ingreso', 'Completado', 250.00),
(2, 1, 3, '2024-01-16', 'Examen periódico anual', 'En Proceso', 330.00),
(3, 2, 3, '2024-01-17', 'Examen de retorno al trabajo', 'Pendiente', 400.00),
(4, 3, 3, '2024-01-18', 'Examen pre-ingreso', 'Pendiente', 250.00)
ON CONFLICT DO NOTHING;

-- 11. Exámenes por admisión
INSERT INTO admision_examenes (admision_id, tipo_examen_id, fecha_programada, estado, medico_id) VALUES
(1, 1, '2024-01-15 09:00:00', 'Completado', 2),
(2, 1, '2024-01-16 10:00:00', 'En Proceso', 2),
(2, 3, '2024-01-16 10:30:00', 'En Proceso', 2),
(2, 4, '2024-01-16 11:00:00', 'En Proceso', 2),
(3, 1, '2024-01-17 08:30:00', 'Programado', 2),
(3, 5, '2024-01-17 09:30:00', 'Programado', 2),
(4, 1, '2024-01-18 14:00:00', 'Programado', 2)
ON CONFLICT DO NOTHING;

-- 12. Historia clínica de ejemplo
INSERT INTO historia_clinica (paciente_id, medico_id, fecha_consulta, motivo_consulta, antecedentes_personales, antecedentes_familiares, antecedentes_laborales, examen_fisico, diagnostico, tratamiento, observaciones) VALUES
(1, 2, '2024-01-15', 'Examen pre-ingreso', 'HTA controlada, alergia a penicilina', 'Padre con diabetes tipo 2', 'Operario de construcción - 5 años', 'PA: 120/80, FC: 72, T: 36.5, peso: 68kg, talla: 170cm', 'Apto para trabajo', 'Ninguno', 'Paciente en buenas condiciones generales'),
(2, 2, '2024-01-16', 'Examen periódico', 'Ninguno', 'Madre con hipotiroidismo', 'Operario de construcción - 8 años', 'PA: 130/85, FC: 75, T: 36.8, peso: 75kg, talla: 175cm', 'Ligera elevación de presión arterial', 'Control dietético y ejercicio', 'Seguimiento en 3 meses')
ON CONFLICT DO NOTHING;

-- 13. Resultados de laboratorio de ejemplo
INSERT INTO laboratorio_muestras (admision_examen_id, codigo_muestra, fecha_recepcion, estado, usuario_registro_id) VALUES
(1, 'MUE-20240115-001', '2024-01-15 10:00:00', 'Completada', 4),
(2, 'MUE-20240116-001', '2024-01-16 11:00:00', 'En Proceso', 4),
(6, 'MUE-20240117-001', '2024-01-17 09:00:00', 'Recibida', 4)
ON CONFLICT DO NOTHING;

-- 14. Resultados específicos
INSERT INTO laboratorio_resultados (muestra_id, nombre_examen, resultado, valores_referencia, estado, observaciones, usuario_registro_id) VALUES
(1, 'Hemoglobina', '15.1 g/dL', '13.5-17.5 g/dL', 'Normal', '', 4),
(1, 'Glucosa', '95 mg/dL', '70-110 mg/dL', 'Normal', 'En ayunas', 4),
(1, 'Colesterol Total', '185 mg/dL', '<200 mg/dL', 'Normal', '', 4)
ON CONFLICT DO NOTHING;

-- 15. Conceptos de aptitud
INSERT INTO conceptos_aptitud (admision_id, medico_id, concepto, restricciones, observaciones, fecha_emision, estado) VALUES
(1, 2, 'Apto', 'Uso de protección auditiva en áreas ruidosas', 'Paciente en buenas condiciones para trabajo', '2024-01-15', 'Emitido')
ON CONFLICT DO NOTHING;

-- 16. Facturas de ejemplo
INSERT INTO facturas (admision_id, tipo_comprobante, numero_factura, fecha_emision, fecha_vencimiento, subtotal, igv, total, estado, empresa_id) VALUES
(1, 'BOLETA', 'B001', '2024-01-15', '2024-01-30', 211.86, 38.14, 250.00, 'Pagada', 1),
(2, 'FACTURA', 'F001', '2024-01-16', '2024-01-31', 279.66, 50.34, 330.00, 'Pendiente', 1)
ON CONFLICT DO NOTHING;

-- 17. Pagos de ejemplo
INSERT INTO pagos (factura_id, monto, fecha_pago, metodo_pago, referencia, usuario_registro_id) VALUES
(1, 250.00, '2024-01-15 16:30:00', 'Efectivo', 'PAGO-001', 3)
ON CONFLICT DO NOTHING;

-- 18. Logística de servicios
--INSERT INTO logistica_servicios (admision_examen_id, estado, ubicacion_actual, fecha_actualizacion, usuario_actualizacion_id) VALUES
--(1, 'Completado', 'Clínica - Área de Consultorios', '2024-01-15 17:00:00', 2),
--(2, 'En Proceso en Lab', 'Laboratorio - Área de Análisis', '2024-01-16 12:00:00', 4),
--(3, 'En Camino a Lab', 'En transporte', '2024-01-17 09:15:00', 3),
--(4, 'Muestra Recibida', 'Recepción de Laboratorio', '2024-01-17 09:30:00', 4)
--ON CONFLICT DO NOTHING;

-- Mensaje de confirmación
DO $$
BEGIN
    RAISE NOTICE '✅ Datos de ejemplo insertados exitosamente';
    RAISE NOTICE '📊 Resumen:';
    RAISE NOTICE '   - % pacientes registrados', (SELECT COUNT(*) FROM pacientes);
    RAISE NOTICE '   - % admisiones creadas', (SELECT COUNT(*) FROM admisiones);
    RAISE NOTICE '   - % tipos de examen disponibles', (SELECT COUNT(*) FROM tipo_examen);
    RAISE NOTICE '   - % productos en inventario', (SELECT COUNT(*) FROM productos_inventario);
    RAISE NOTICE '👤 Usuarios de prueba:';
    RAISE NOTICE '   - admin / admin123 (Administrador)';
    RAISE NOTICE '   - medico1 / medico123 (Médico Ocupacional)';
    RAISE NOTICE '   - admisiones1 / admisiones123 (Admisiones)';
    RAISE NOTICE '   - lab1 / lab123 (Laboratorio)';
END $$;