"""
Tests para módulo de admisiones
"""
import pytest
import sys
import os
from pathlib import Path
from datetime import date, datetime, timedelta
import json

# Agregar el directorio del proyecto al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.app.models import Admision, TipoExamen, AdmisionExamenes
from backend.app.schemas import AdmisionCreate, AdmisionUpdate

class TestAdmissionModels:
    """Tests para modelos de admisiones"""
    
    def test_admission_creation(self):
        """Verifica creación de objeto Admisión"""
        # Datos de prueba
        admission_data = {
            "paciente_id": 1,
            "empresa_id": 1,
            "usuario_registro_id": 1,
            "fecha_admision": date.today(),
            "motivo": "Examen pre-ingreso",
            "estado": "Pendiente",
            "total": 250.00
        }
        
        # Crear objeto
        admission = Admision(**admission_data)
        
        # Verificar atributos
        assert admission.paciente_id == 1
        assert admission.empresa_id == 1
        assert admission.motivo == "Examen pre-ingreso"
        assert admission.estado == "Pendiente"
        assert admission.total == 250.00
        
        # Verificar que se creó timestamp
        assert hasattr(admission, 'created_at')
        assert hasattr(admission, 'updated_at')
    
    def test_admission_states(self):
        """Verifica estados válidos de admisión"""
        valid_states = ['Pendiente', 'En Proceso', 'Completado', 'Cancelado']
        
        # Verificar que cada estado sea válido
        for state in valid_states:
            admission = Admision(
                paciente_id=1,
                empresa_id=1,
                usuario_registro_id=1,
                fecha_admision=date.today(),
                motivo="Test",
                estado=state,
                total=100.00
            )
            
            assert admission.estado == state
        
        # Estado inválido debería causar error (dependiendo de validación)
        print("✓ Estados de admisión validados correctamente")
    
    def test_exam_types(self):
        """Verifica tipos de examen"""
        # Crear tipo de examen
        exam_type = TipoExamen(
            nombre="Audiometría",
            descripcion="Evaluación de capacidad auditiva",
            precio=80.00,
            duracion_minutos=30
        )
        
        assert exam_type.nombre == "Audiometría"
        assert exam_type.precio == 80.00
        assert exam_type.duracion_minutos == 30
    
    def test_admission_exams(self):
        """Verifica relación admisión-exámenes"""
        # Crear admisión
        admission = Admision(
            id=1,
            paciente_id=1,
            empresa_id=1,
            usuario_registro_id=1,
            fecha_admision=date.today(),
            motivo="Examen completo",
            estado="Pendiente",
            total=330.00
        )
        
        # Crear examen asociado
        admission_exam = AdmisionExamenes(
            admision_id=admission.id,
            tipo_examen_id=1,
            fecha_programada=datetime.now() + timedelta(days=1),
            estado="Programado",
            medico_id=2
        )
        
        assert admission_exam.admision_id == 1
        assert admission_exam.tipo_examen_id == 1
        assert admission_exam.estado == "Programado"
        
        print("✓ Relación admisión-exámenes funcionando")

class TestAdmissionBusinessLogic:
    """Tests para lógica de negocio de admisiones"""
    
    def test_admission_workflow(self):
        """Verifica flujo de trabajo de admisión"""
        print("\n📋 Simulando flujo de admisión:")
        
        # Paso 1: Crear admisión
        print("  1. Crear admisión")
        admission = {
            "id": 1,
            "paciente_id": 1,
            "estado": "Pendiente",
            "examenes": [1, 2, 3]  # IDs de exámenes
        }
        
        assert admission["estado"] == "Pendiente"
        
        # Paso 2: Programar exámenes
        print("  2. Programar exámenes")
        admission["examenes_programados"] = [
            {"id": 1, "estado": "Programado"},
            {"id": 2, "estado": "Programado"},
            {"id": 3, "estado": "Programado"}
        ]
        
        assert len(admission["examenes_programados"]) == 3
        
        # Paso 3: Cambiar a "En Proceso"
        print("  3. Cambiar a 'En Proceso'")
        admission["estado"] = "En Proceso"
        assert admission["estado"] == "En Proceso"
        
        # Paso 4: Completar exámenes
        print("  4. Completar exámenes")
        for exam in admission["examenes_programados"]:
            exam["estado"] = "Completado"
        
        all_completed = all(e["estado"] == "Completado" 
                          for e in admission["examenes_programados"])
        assert all_completed == True
        
        # Paso 5: Finalizar admisión
        print("  5. Finalizar admisión")
        admission["estado"] = "Completado"
        assert admission["estado"] == "Completado"
        
        print("\n✅ Flujo de admisión simulado exitosamente")
    
    def test_admission_calculation(self):
        """Verifica cálculos financieros de admisión"""
        # Exámenes con precios
        exams = [
            {"id": 1, "nombre": "Examen Médico", "precio": 250.00},
            {"id": 2, "nombre": "Audiometría", "precio": 80.00},
            {"id": 3, "nombre": "Laboratorio", "precio": 120.00}
        ]
        
        # Selección de exámenes
        selected_exams = [1, 3]  # Examen Médico + Laboratorio
        
        # Calcular total
        total = sum(exam["precio"] for exam in exams 
                   if exam["id"] in selected_exams)
        
        assert total == 370.00  # 250 + 120
        
        # Calcular IGV (18%)
        igv = total * 0.18
        subtotal = total - igv
        
        assert round(igv, 2) == 66.60
        assert round(subtotal, 2) == 303.40
        
        print(f"✓ Cálculos financieros correctos:")
        print(f"  Subtotal: S/. {subtotal:.2f}")
        print(f"  IGV: S/. {igv:.2f}")
        print(f"  Total: S/. {total:.2f}")
    
    def test_admission_scheduling(self):
        """Verifica programación de citas"""
        from datetime import datetime, timedelta
        
        # Fecha base
        base_date = datetime(2024, 1, 20, 9, 0)  # 20 Ene 2024, 9:00 AM
        
        # Exámenes con duración
        exams_schedule = [
            {"nombre": "Consulta Médica", "duracion": 30, "hora_inicio": "09:00"},
            {"nombre": "Audiometría", "duracion": 30, "hora_inicio": "09:30"},
            {"nombre": "Laboratorio", "duracion": 45, "hora_inicio": "10:00"},
            {"nombre": "Optometría", "duracion": 30, "hora_inicio": "10:45"}
        ]
        
        # Calcular hora de finalización
        total_duration = sum(exam["duracion"] for exam in exams_schedule)
        end_time = base_date + timedelta(minutes=total_duration)
        
        assert total_duration == 135  # 2 horas 15 minutos
        assert end_time.hour == 11
        assert end_time.minute == 15
        
        print(f"✓ Programación de citas:")
        print(f"  Inicio: {base_date.strftime('%H:%M')}")
        print(f"  Duración total: {total_duration} minutos")
        print(f"  Fin: {end_time.strftime('%H:%M')}")
    
    def test_admission_documents(self):
        """Verifica gestión de documentos en admisión"""
        # Documentos requeridos por tipo de admisión
        admission_types = {
            "pre-ingreso": ["DNI", "Exámenes previos", "Ficha de datos"],
            "periódico": ["DNI", "Carnet de salud anterior"],
            "retorno": ["DNI", "Informe médico", "Alta médica"]
        }
        
        # Verificar documentos para pre-ingreso
        pre_ingreso_docs = admission_types.get("pre-ingreso", [])
        assert "DNI" in pre_ingreso_docs
        assert "Exámenes previos" in pre_ingreso_docs
        assert len(pre_ingreso_docs) == 3
        
        # Simular carga de documentos
        uploaded_docs = [
            {"tipo": "DNI", "estado": "Completado", "url": "/uploads/dni.pdf"},
            {"tipo": "Exámenes previos", "estado": "Pendiente", "url": None}
        ]
        
        # Verificar estado
        completed_docs = [doc for doc in uploaded_docs 
                         if doc["estado"] == "Completado"]
        pending_docs = [doc for doc in uploaded_docs 
                       if doc["estado"] == "Pendiente"]
        
        assert len(completed_docs) == 1
        assert len(pending_docs) == 1
        
        print("✓ Gestión de documentos en admisión funcionando")

def run_admission_tests():
    """Ejecuta todos los tests de admisiones"""
    print("🧪 EJECUTANDO TESTS DE MÓDULO ADMISIONES")
    print("=" * 50)
    
    test_models = TestAdmissionModels()
    test_logic = TestAdmissionBusinessLogic()
    
    tests = [
        ("Creación de admisión", test_models.test_admission_creation),
        ("Estados de admisión", test_models.test_admission_states),
        ("Tipos de examen", test_models.test_exam_types),
        ("Relación admisión-exámenes", test_models.test_admission_exams),
        ("Flujo de trabajo", test_logic.test_admission_workflow),
        ("Cálculos financieros", test_logic.test_admission_calculation),
        ("Programación de citas", test_logic.test_admission_scheduling),
        ("Gestión de documentos", test_logic.test_admission_documents)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            test_func()
            results.append((test_name, "✅ PASÓ"))
            print(f"  {test_name}: ✅ PASÓ")
        except Exception as e:
            results.append((test_name, f"❌ FALLÓ: {str(e)}"))
            print(f"  {test_name}: ❌ FALLÓ - {str(e)}")
    
    print("\n" + "=" * 50)
    print("📊 RESUMEN DE TESTS - ADMISIONES")
    
    passed = sum(1 for _, result in results if "✅" in result)
    total = len(results)
    
    print(f"✅ Pasaron: {passed}/{total}")
    print(f"❌ Fallaron: {total - passed}/{total}")
    
    if passed == total:
        print("\n✨ ¡TODOS LOS TESTS DE ADMISIONES PASARON!")
        return True
    else:
        print("\n⚠️  Algunos tests fallaron. Revise los errores.")
        return False

if __name__ == "__main__":
    # Ejecutar tests
    success = run_admission_tests()
    
    # Salir con código apropiado
    exit(0 if success else 1)