"""
Utilidades de conexión a base de datos para Streamlit
"""
import streamlit as st
import requests
import pandas as pd
from typing import Dict, List, Optional, Any
from datetime import datetime, date
import json
from components.auth import auth_manager

class APIClient:
    """Cliente para interactuar con la API del backend"""
    
    def __init__(self, base_url: str = None):
        self.base_url = base_url or st.session_state.get("api_url", "http://localhost:8000")
        self.headers = {}
        self._update_headers()
    
    def _update_headers(self):
        """Actualiza headers con token de autenticación"""
        token = auth_manager.get_token()
        if token:
            self.headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
        else:
            self.headers = {"Content-Type": "application/json"}
    
    def _handle_response(self, response):
        """Maneja respuesta de la API"""
        if response.status_code in [200, 201]:
            try:
                return response.json()
            except:
                return {"success": True, "message": "Operación exitosa"}
        elif response.status_code == 401:
            st.error("🔒 Sesión expirada. Por favor inicie sesión nuevamente.")
            auth_manager.logout()
            st.rerun()
            return None
        elif response.status_code == 403:
            st.error("🚫 Acceso denegado. No tiene permisos para esta acción.")
            return None
        elif response.status_code == 404:
            st.error("📭 Recurso no encontrado")
            return None
        else:
            try:
                error_data = response.json()
                st.error(f"❌ Error: {error_data.get('detail', response.text)}")
            except:
                st.error(f"❌ Error: {response.text}")
            return None
    
    # --- PACIENTES ---
    
    def search_patient_by_dni(self, dni: str) -> Optional[Dict]:
        """Busca paciente por DNI"""
        self._update_headers()
        response = requests.get(
            f"{self.base_url}/patients/search",
            params={"dni": dni},
            headers=self.headers
        )
        return self._handle_response(response)
    
    def create_patient(self, patient_data: Dict) -> Optional[Dict]:
        """Crea nuevo paciente"""
        self._update_headers()
        response = requests.post(
            f"{self.base_url}/patients/",
            json=patient_data,
            headers=self.headers
        )
        return self._handle_response(response)
    
    def get_patient_admissions(self, patient_id: int) -> List[Dict]:
        """Obtiene admisiones de un paciente"""
        self._update_headers()
        response = requests.get(
            f"{self.base_url}/patients/{patient_id}/admissions",
            headers=self.headers
        )
        result = self._handle_response(response)
        return result if result else []
    
    # --- ADMISIONES ---
    
    def create_admission(self, admission_data: Dict) -> Optional[Dict]:
        """Crea nueva admisión"""
        self._update_headers()
        response = requests.post(
            f"{self.base_url}/admissions/",
            json=admission_data,
            headers=self.headers
        )
        return self._handle_response(response)
    
    def get_admission_details(self, admission_id: int) -> Optional[Dict]:
        """Obtiene detalles de una admisión"""
        self._update_headers()
        response = requests.get(
            f"{self.base_url}/admissions/{admission_id}",
            headers=self.headers
        )
        return self._handle_response(response)
    
    # --- HISTORIA CLÍNICA ---
    
    def get_clinical_history(self, patient_id: int) -> List[Dict]:
        """Obtiene historia clínica de paciente"""
        self._update_headers()
        response = requests.get(
            f"{self.base_url}/clinical-history/patient/{patient_id}",
            headers=self.headers
        )
        result = self._handle_response(response)
        return result if result else []
    
    def create_clinical_entry(self, entry_data: Dict) -> Optional[Dict]:
        """Crea nueva entrada en historia clínica"""
        self._update_headers()
        response = requests.post(
            f"{self.base_url}/clinical-history/",
            json=entry_data,
            headers=self.headers
        )
        return self._handle_response(response)
    
    # --- LABORATORIO ---
    
    def get_lab_samples(self, estado: str = "Recibida,En Proceso") -> List[Dict]:
        """Obtiene muestras de laboratorio"""
        self._update_headers()
        response = requests.get(
            f"{self.base_url}/laboratory/samples",
            params={"estado": estado},
            headers=self.headers
        )
        result = self._handle_response(response)
        return result if result else []
    
    def register_lab_results(self, sample_id: int, results_data: Dict) -> Optional[Dict]:
        """Registra resultados de laboratorio"""
        self._update_headers()
        response = requests.post(
            f"{self.base_url}/laboratory/samples/{sample_id}/results",
            json=results_data,
            headers=self.headers
        )
        return self._handle_response(response)
    
    # --- CONCEPTO DE APTITUD ---
    
    def create_fitness_concept(self, admission_id: int, concept_data: Dict) -> Optional[Dict]:
        """Crea concepto de aptitud"""
        self._update_headers()
        response = requests.post(
            f"{self.base_url}/admissions/{admission_id}/concepto-aptitud",
            json=concept_data,
            headers=self.headers
        )
        return self._handle_response(response)
    
    # --- FACTURACIÓN ---
    
    def get_invoices(self, estado: str = "Pendiente") -> List[Dict]:
        """Obtiene facturas por estado"""
        self._update_headers()
        response = requests.get(
            f"{self.base_url}/billing/invoices",
            params={"estado": estado},
            headers=self.headers
        )
        result = self._handle_response(response)
        return result if result else []
    
    def register_payment(self, payment_data: Dict) -> Optional[Dict]:
        """Registra pago"""
        self._update_headers()
        response = requests.post(
            f"{self.base_url}/billing/payments",
            json=payment_data,
            headers=self.headers
        )
        return self._handle_response(response)
    
    def get_daily_report(self, report_date: date) -> Optional[Dict]:
        """Obtiene reporte diario de caja"""
        self._update_headers()
        response = requests.get(
            f"{self.base_url}/billing/daily-report",
            params={"date": report_date.isoformat()},
            headers=self.headers
        )
        return self._handle_response(response)
    
    # --- INVENTARIO ---
    
    def get_inventory_items(self, low_stock: bool = False) -> List[Dict]:
        """Obtiene items de inventario"""
        self._update_headers()
        params = {}
        if low_stock:
            params["low_stock"] = "true"
        
        response = requests.get(
            f"{self.base_url}/inventory/items",
            params=params,
            headers=self.headers
        )
        result = self._handle_response(response)
        return result if result else []
    
    def register_inventory_movement(self, movement_data: Dict) -> Optional[Dict]:
        """Registra movimiento de inventario"""
        self._update_headers()
        response = requests.post(
            f"{self.base_url}/inventory/movements",
            json=movement_data,
            headers=self.headers
        )
        return self._handle_response(response)
    
    # --- LOGÍSTICA ---
    
    def update_service_logistics(self, admission_examen_id: int, status_data: Dict) -> Optional[Dict]:
        """Actualiza estado logístico de servicio"""
        self._update_headers()
        response = requests.put(
            f"{self.base_url}/logistics/services/{admission_examen_id}",
            json=status_data,
            headers=self.headers
        )
        return self._handle_response(response)
    
    def get_service_tracking(self, admission_id: int = None) -> List[Dict]:
        """Obtiene seguimiento de servicios"""
        self._update_headers()
        params = {}
        if admission_id:
            params["admission_id"] = str(admission_id)
        
        response = requests.get(
            f"{self.base_url}/logistics/tracking",
            params=params,
            headers=self.headers
        )
        result = self._handle_response(response)
        return result if result else []
    
    # --- ADMINISTRACIÓN ---
    
    def get_users(self) -> List[Dict]:
        """Obtiene lista de usuarios"""
        self._update_headers()
        response = requests.get(
            f"{self.base_url}/users/",
            headers=self.headers
        )
        result = self._handle_response(response)
        return result if result else []
    
    def create_user(self, user_data: Dict) -> Optional[Dict]:
        """Crea nuevo usuario"""
        self._update_headers()
        response = requests.post(
            f"{self.base_url}/users/",
            json=user_data,
            headers=self.headers
        )
        return self._handle_response(response)
    
    def get_clinic_settings(self) -> Optional[Dict]:
        """Obtiene configuración de la clínica"""
        self._update_headers()
        response = requests.get(
            f"{self.base_url}/admin/settings",
            headers=self.headers
        )
        return self._handle_response(response)
    
    def update_clinic_settings(self, settings_data: Dict) -> Optional[Dict]:
        """Actualiza configuración de la clínica"""
        self._update_headers()
        response = requests.put(
            f"{self.base_url}/admin/settings",
            json=settings_data,
            headers=self.headers
        )
        return self._handle_response(response)
    
    # --- UTILIDADES GENERALES ---
    
    def get_exam_types(self) -> List[Dict]:
        """Obtiene tipos de exámenes disponibles"""
        self._update_headers()
        response = requests.get(
            f"{self.base_url}/exams/types",
            headers=self.headers
        )
        result = self._handle_response(response)
        return result if result else []
    
    def get_companies(self) -> List[Dict]:
        """Obtiene lista de empresas"""
        self._update_headers()
        response = requests.get(
            f"{self.base_url}/companies/",
            headers=self.headers
        )
        result = self._handle_response(response)
        return result if result else []

# Instancia global
api_client = APIClient()