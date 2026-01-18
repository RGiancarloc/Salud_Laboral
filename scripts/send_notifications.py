#!/usr/bin/env python3
"""
Script para envío de notificaciones automáticas
"""
import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
import requests
import json
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

class NotificationSender:
    """Enviador de notificaciones por email y otros canales"""
    
    def __init__(self):
        # Configuración de email
        self.smtp_host = os.getenv('SMTP_HOST', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.smtp_user = os.getenv('SMTP_USER', '')
        self.smtp_password = os.getenv('SMTP_PASSWORD', '')
        self.email_from = os.getenv('EMAIL_FROM', 'noreply@clinicaocupacional.com')
        
        # Configuración de la aplicación
        self.api_url = os.getenv('API_URL', 'http://localhost:8000')
        self.clinica_nombre = os.getenv('CLINICA_NOMBRE', 'Clínica Ocupacional')
        
        # Verificar configuración
        self._check_config()
    
    def _check_config(self):
        """Verifica configuración mínima"""
        if not self.smtp_user or not self.smtp_password:
            print("⚠️  Advertencia: Configuración de email incompleta")
            print("   Configure SMTP_USER y SMTP_PASSWORD en .env")
    
    def send_email(self, to_email: str, subject: str, body: str, 
                   is_html: bool = False, attachments: List[Dict] = None) -> bool:
        """
        Envía email
        
        Args:
            to_email: Email destino
            subject: Asunto
            body: Cuerpo del mensaje
            is_html: Si el cuerpo es HTML
            attachments: Lista de adjuntos
        
        Returns:
            bool: True si se envió exitosamente
        """
        if not self.smtp_user or not self.smtp_password:
            print(f"❌ No se puede enviar email a {to_email}: Configuración SMTP incompleta")
            return False
        
        try:
            # Crear mensaje
            msg = MIMEMultipart()
            msg['From'] = self.email_from
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Agregar cuerpo
            if is_html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            # Agregar adjuntos si existen
            if attachments:
                for attachment in attachments:
                    if 'path' in attachment:
                        with open(attachment['path'], 'rb') as f:
                            part = MIMEApplication(f.read(), Name=attachment.get('filename', 'adjunto'))
                        
                        part['Content-Disposition'] = f'attachment; filename="{attachment.get("filename", "adjunto")}"'
                        msg.attach(part)
            
            # Conectar y enviar
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            print(f"✅ Email enviado a: {to_email}")
            return True
            
        except Exception as e:
            print(f"❌ Error enviando email a {to_email}: {str(e)}")
            return False
    
    def send_admission_confirmation(self, admission_data: Dict):
        """Envía confirmación de admisión"""
        patient_name = f"{admission_data.get('paciente_nombre', '')} {admission_data.get('paciente_apellido', '')}"
        patient_email = admission_data.get('paciente_email')
        
        if not patient_email:
            print(f"⚠️  Paciente {patient_name} no tiene email registrado")
            return False
        
        subject = f"Confirmación de Admisión - {self.clinica_nombre}"
        
        body = f"""
        Estimado/a {patient_name},
        
        Le confirmamos que su admisión ha sido registrada exitosamente.
        
        📋 Detalles de la admisión:
        - Fecha: {admission_data.get('fecha_admision')}
        - Motivo: {admission_data.get('motivo')}
        - Número de admisión: {admission_data.get('id')}
        
        Por favor, presente:
        1. Su DNI original
        2. Los documentos solicitados
        3. Llegue 15 minutos antes de su cita
        
        📍 Dirección: {os.getenv('CLINICA_DIRECCION', '')}
        📞 Teléfono: {os.getenv('CLINICA_TELEFONO', '')}
        
        Saludos cordiales,
        {self.clinica_nombre}
        """
        
        return self.send_email(patient_email, subject, body)
    
    def send_lab_results_notification(self, sample_data: Dict, results: List[Dict]):
        """Envía notificación de resultados de laboratorio"""
        patient_name = sample_data.get('paciente')
        patient_email = sample_data.get('paciente_email')
        company_email = sample_data.get('empresa_email')
        
        if not patient_email:
            print(f"⚠️  No se puede notificar resultados: Paciente sin email")
            return False
        
        # Email al paciente
        subject_patient = f"Resultados de Laboratorio Disponibles - {self.clinica_nombre}"
        
        body_patient = f"""
        Estimado/a {patient_name},
        
        Le informamos que los resultados de sus exámenes de laboratorio ya están disponibles.
        
        🔬 Examen: {sample_data.get('examen')}
        📅 Fecha: {sample_data.get('fecha_recepcion')}
        
        Puede acceder a sus resultados a través de nuestro portal de pacientes o solicitarlos en recepción.
        
        Para cualquier consulta, no dude en contactarnos.
        
        Saludos,
        Departamento de Laboratorio
        {self.clinica_nombre}
        """
        
        self.send_email(patient_email, subject_patient, body_patient)
        
        # Email a la empresa (si tiene email)
        if company_email:
            subject_company = f"Resultados de Laboratorio - {patient_name}"
            
            body_company = f"""
            Estimados señores,
            
            Le informamos que los resultados de laboratorio del trabajador {patient_name} ya están disponibles.
            
            Trabajador: {patient_name}
            DNI: {sample_data.get('dni')}
            Examen: {sample_data.get('examen')}
            Fecha: {sample_data.get('fecha_recepcion')}
            
            Los resultados están disponibles para su revisión según los protocolos establecidos.
            
            Saludos cordiales,
            {self.clinica_nombre}
            """
            
            self.send_email(company_email, subject_company, body_company)
        
        return True
    
    def send_fitness_concept_notification(self, concept_data: Dict):
        """Envía notificación de concepto de aptitud"""
        patient_name = concept_data.get('patient_name')
        patient_email = concept_data.get('patient_email')
        company_email = concept_data.get('company_email')
        concept = concept_data.get('concept')
        pdf_path = concept_data.get('pdf_path')
        
        if not patient_email:
            print(f"⚠️  No se puede notificar concepto: Paciente sin email")
            return False
        
        # Preparar adjuntos
        attachments = []
        if pdf_path and os.path.exists(pdf_path):
            attachments.append({
                'path': pdf_path,
                'filename': f"Concepto_Aptitud_{patient_name.replace(' ', '_')}.pdf"
            })
        
        # Email al paciente
        subject_patient = f"Informe de Aptitud Laboral - {self.clinica_nombre}"
        
        body_patient = f"""
        Estimado/a {patient_name},
        
        Le informamos que su informe de aptitud laboral ha sido emitido.
        
        📋 Resultado: {concept}
        📅 Fecha de evaluación: {concept_data.get('evaluation_date')}
        👨‍⚕️ Médico evaluador: {concept_data.get('doctor_name')}
        
        Encontrará el informe completo adjunto a este correo.
        
        Para cualquier consulta sobre su evaluación, puede contactar a nuestro departamento médico.
        
        Saludos cordiales,
        {self.clinica_nombre}
        """
        
        self.send_email(patient_email, subject_patient, body_patient, 
                       attachments=attachments)
        
        # Email a la empresa
        if company_email:
            subject_company = f"Informe de Aptitud Laboral - {patient_name}"
            
            body_company = f"""
            Estimados señores,
            
            Le informamos que el informe de aptitud laboral del trabajador {patient_name} ha sido emitido.
            
            Trabajador: {patient_name}
            DNI: {concept_data.get('patient_dni')}
            Resultado: {concept}
            Fecha de evaluación: {concept_data.get('evaluation_date')}
            
            El informe se adjunta a este correo para sus registros.
            
            Saludos cordiales,
            {self.clinica_nombre}
            """
            
            self.send_email(company_email, subject_company, body_company,
                           attachments=attachments)
        
        return True
    
    def send_payment_reminder(self, invoice_data: Dict):
        """Envía recordatorio de pago"""
        patient_name = invoice_data.get('patient_name')
        patient_email = invoice_data.get('patient_email')
        company_email = invoice_data.get('company_email')
        
        if not patient_email and not company_email:
            print(f"⚠️  No se puede enviar recordatorio: Sin emails de contacto")
            return False
        
        subject = f"Recordatorio de Pago - Factura {invoice_data.get('full_number')}"
        
        body = f"""
        Estimado/a,
        
        Le recordamos que tiene un pago pendiente.
        
        📄 Factura: {invoice_data.get('full_number')}
        💰 Monto pendiente: S/. {invoice_data.get('remaining_amount', 0):.2f}
        📅 Fecha de vencimiento: {invoice_data.get('due_date')}
        
        Puede realizar el pago en nuestras oficinas o a través de transferencia bancaria.
        
        Datos para transferencia:
        Banco: Banco de Crédito del Perú
        Cuenta: 194-12345678-1-45
        RUC: {os.getenv('CLINICA_RUC', '')}
        Razón Social: {self.clinica_nombre}
        
        Agradecemos su puntualidad.
        
        Saludos,
        Departamento de Tesorería
        {self.clinica_nombre}
        """
        
        # Enviar al paciente si tiene email
        if patient_email:
            self.send_email(patient_email, subject, body)
        
        # Enviar a la empresa si tiene email
        if company_email:
            self.send_email(company_email, subject, body)
        
        return True
    
    def send_appointment_reminder(self, appointment_data: Dict):
        """Envía recordatorio de cita"""
        patient_email = appointment_data.get('patient_email')
        if not patient_email:
            return False
        
        subject = f"Recordatorio de Cita - {self.clinica_nombre}"
        
        body = f"""
        Estimado/a {appointment_data.get('patient_name')},
        
        Le recordamos que tiene una cita programada para mañana.
        
        📅 Fecha: {appointment_data.get('date')}
        🕒 Hora: {appointment_data.get('time')}
        🏥 Área: {appointment_data.get('area')}
        
        Por favor:
        - Llegue 15 minutos antes
        - Traiga su DNI original
        - Traiga los documentos solicitados
        
        Si necesita reprogramar, contáctenos con 24 horas de anticipación.
        
        📍 {os.getenv('CLINICA_DIRECCION', '')}
        📞 {os.getenv('CLINICA_TELEFONO', '')}
        
        Saludos,
        {self.clinica_nombre}
        """
        
        return self.send_email(patient_email, subject, body)
    
    def check_pending_notifications(self):
        """Verifica y envía notificaciones pendientes"""
        print("🔍 Verificando notificaciones pendientes...")
        
        try:
            # Obtener admisiones del día siguiente
            tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
            
            # En un sistema real, esto consultaría la base de datos
            # Por ahora, simulamos algunas notificaciones
            
            print(f"✅ Verificación completada para {tomorrow}")
            
        except Exception as e:
            print(f"❌ Error verificando notificaciones: {e}")

def test_email_config():
    """Prueba la configuración de email"""
    sender = NotificationSender()
    
    print("🧪 Probando configuración de email...")
    
    test_email = input("Ingrese email de prueba (o presione Enter para usar ejemplo@example.com): ")
    test_email = test_email.strip() or "ejemplo@example.com"
    
    subject = "Prueba de Notificación - Sistema de Salud Laboral"
    body = """
    Este es un email de prueba del Sistema de Salud Laboral.
    
    Si recibió este correo, la configuración de email está funcionando correctamente.
    
    Saludos,
    Sistema de Notificaciones Automáticas
    """
    
    print(f"📧 Enviando email de prueba a: {test_email}")
    
    success = sender.send_email(test_email, subject, body)
    
    if success:
        print("✅ ¡Prueba exitosa! Revise su bandeja de entrada.")
    else:
        print("❌ La prueba falló. Revise la configuración SMTP.")

def send_daily_reminders():
    """Envía recordatorios diarios"""
    sender = NotificationSender()
    
    print("🔔 Enviando recordatorios diarios...")
    
    # En un sistema real, aquí se consultaría la base de datos
    # para obtener citas del día siguiente, pagos vencidos, etc.
    
    print("✅ Recordatorios procesados")

def main():
    """Función principal"""
    print("🔔 SISTEMA DE NOTIFICACIONES - SALUD LABORAL")
    print("=" * 50)
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "test":
            test_email_config()
        elif command == "reminders":
            send_daily_reminders()
        elif command == "check":
            sender = NotificationSender()
            sender.check_pending_notifications()
        else:
            print("Comandos disponibles:")
            print("  test        - Prueba configuración de email")
            print("  reminders   - Envía recordatorios diarios")
            print("  check       - Verifica notificaciones pendientes")
    else:
        print("Uso: python send_notifications.py [comando]")
        print("\nComandos:")
        print("  test        - Prueba configuración de email")
        print("  reminders   - Envía recordatorios diarios")
        print("  check       - Verifica notificaciones pendientes")

if __name__ == "__main__":
    main()