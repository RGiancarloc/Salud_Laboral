#!/usr/bin/env python3
"""
Script para generación de PDFs
"""
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
import jinja2
from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration
import base64
import io

class PDFGenerator:
    """Generador de documentos PDF"""
    
    def __init__(self, templates_dir: str = "templates"):
        self.templates_dir = Path(templates_dir)
        self.font_config = FontConfiguration()
        
        # Crear directorio de templates si no existe
        self.templates_dir.mkdir(exist_ok=True)
        
        # Crear templates por defecto
        self._create_default_templates()
    
    def _create_default_templates(self):
        """Crea templates HTML por defecto"""
        
        # Template para concepto de aptitud
        concepto_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>Informe de Aptitud Laboral</title>
            <style>
                @page {
                    size: A4;
                    margin: 2cm;
                    
                    @top-center {
                        content: "Informe de Aptitud Laboral";
                        font-size: 14px;
                        font-weight: bold;
                    }
                    
                    @bottom-center {
                        content: "Página " counter(page) " de " counter(pages);
                        font-size: 10px;
                    }
                }
                
                body {
                    font-family: 'Helvetica', 'Arial', sans-serif;
                    font-size: 12px;
                    line-height: 1.4;
                    color: #333;
                }
                
                .header {
                    text-align: center;
                    margin-bottom: 30px;
                    border-bottom: 2px solid #2c5282;
                    padding-bottom: 15px;
                }
                
                .logo {
                    max-width: 150px;
                    margin-bottom: 10px;
                }
                
                .title {
                    font-size: 20px;
                    font-weight: bold;
                    color: #2c5282;
                    margin-bottom: 5px;
                }
                
                .subtitle {
                    font-size: 12px;
                    color: #666;
                }
                
                .section {
                    margin-bottom: 20px;
                    page-break-inside: avoid;
                }
                
                .section-title {
                    font-size: 14px;
                    font-weight: bold;
                    color: #2c5282;
                    border-bottom: 1px solid #e2e8f0;
                    padding-bottom: 5px;
                    margin-bottom: 10px;
                }
                
                .field {
                    margin-bottom: 8px;
                }
                
                .label {
                    font-weight: bold;
                    display: inline-block;
                    width: 180px;
                    color: #4a5568;
                }
                
                .value {
                    display: inline-block;
                }
                
                .result-box {
                    padding: 15px;
                    background-color: #f7fafc;
                    border-left: 4px solid #2c5282;
                    border-radius: 4px;
                    margin-top: 20px;
                }
                
                .result-title {
                    font-size: 16px;
                    font-weight: bold;
                    color: #2c5282;
                    margin-bottom: 10px;
                }
                
                .signature-block {
                    margin-top: 60px;
                    text-align: center;
                }
                
                .signature-line {
                    border-top: 1px solid #333;
                    width: 300px;
                    margin: 20px auto;
                }
                
                .doctor-name {
                    font-weight: bold;
                    margin-top: 5px;
                }
                
                .doctor-info {
                    font-size: 11px;
                    color: #666;
                }
                
                .footer {
                    margin-top: 50px;
                    text-align: center;
                    font-size: 10px;
                    color: #718096;
                    border-top: 1px solid #e2e8f0;
                    padding-top: 10px;
                }
                
                .qr-code {
                    text-align: center;
                    margin-top: 20px;
                }
                
                .qr-code img {
                    width: 100px;
                    height: 100px;
                }
                
                .watermark {
                    opacity: 0.1;
                    position: fixed;
                    top: 50%;
                    left: 50%;
                    transform: translate(-50%, -50%) rotate(-45deg);
                    font-size: 80px;
                    color: #ccc;
                    pointer-events: none;
                }
                
                table {
                    width: 100%;
                    border-collapse: collapse;
                    margin: 10px 0;
                }
                
                th, td {
                    border: 1px solid #e2e8f0;
                    padding: 8px;
                    text-align: left;
                }
                
                th {
                    background-color: #f7fafc;
                    font-weight: bold;
                }
                
                .alert {
                    padding: 10px;
                    border-radius: 4px;
                    margin: 10px 0;
                }
                
                .alert-success {
                    background-color: #c6f6d5;
                    border-left: 4px solid #38a169;
                }
                
                .alert-warning {
                    background-color: #feebc8;
                    border-left: 4px solid #dd6b20;
                }
                
                .alert-danger {
                    background-color: #fed7d7;
                    border-left: 4px solid #e53e3e;
                }
            </style>
        </head>
        <body>
            <div class="watermark">CONFIDENCIAL</div>
            
            <div class="header">
                {% if clinic_logo %}
                <img src="{{ clinic_logo }}" alt="Logo Clínica" class="logo">
                {% endif %}
                <div class="title">INFORME DE APTITUD LABORAL</div>
                <div class="subtitle">Expedido conforme a la Ley N° 29783 de Seguridad y Salud en el Trabajo</div>
                <div class="subtitle">RUC: {{ clinic_ruc }}</div>
            </div>
            
            <div class="section">
                <div class="section-title">📋 Datos del Trabajador</div>
                <div class="field">
                    <span class="label">Nombres y Apellidos:</span>
                    <span class="value">{{ patient_name }}</span>
                </div>
                <div class="field">
                    <span class="label">DNI:</span>
                    <span class="value">{{ patient_dni }}</span>
                </div>
                <div class="field">
                    <span class="label">Fecha de Nacimiento:</span>
                    <span class="value">{{ patient_birth_date }} ({{ patient_age }} años)</span>
                </div>
                <div class="field">
                    <span class="label">Sexo:</span>
                    <span class="value">{{ 'Masculino' if patient_gender == 'M' else 'Femenino' }}</span>
                </div>
                <div class="field">
                    <span class="label">Empresa:</span>
                    <span class="value">{{ company_name }}</span>
                </div>
                <div class="field">
                    <span class="label">RUC Empresa:</span>
                    <span class="value">{{ company_ruc }}</span>
                </div>
            </div>
            
            <div class="section">
                <div class="section-title">📅 Datos de la Evaluación</div>
                <div class="field">
                    <span class="label">Fecha de Evaluación:</span>
                    <span class="value">{{ evaluation_date }}</span>
                </div>
                <div class="field">
                    <span class="label">Motivo de Evaluación:</span>
                    <span class="value">{{ evaluation_reason }}</span>
                </div>
                <div class="field">
                    <span class="label">Médico Evaluador:</span>
                    <span class="value">Dr. {{ doctor_name }}</span>
                </div>
                <div class="field">
                    <span class="label">CMP:</span>
                    <span class="value">{{ doctor_cmp }}</span>
                </div>
            </div>
            
            <div class="result-box">
                <div class="result-title">✅ Resultado de la Evaluación</div>
                
                <div class="field">
                    <span class="label">Concepto de Aptitud:</span>
                    <span class="value">
                        <strong style="font-size: 14px; color: {% if concept == 'Apto' %}#38a169{% elif concept == 'No Apto' %}#e53e3e{% else %}#dd6b20{% endif %}">
                            {{ concept }}
                        </strong>
                    </span>
                </div>
                
                {% if restrictions %}
                <div class="field">
                    <span class="label">Restricciones:</span>
                    <span class="value">{{ restrictions }}</span>
                </div>
                {% endif %}
                
                {% if observations %}
                <div class="field">
                    <span class="label">Observaciones:</span>
                    <span class="value">{{ observations }}</span>
                </div>
                {% endif %}
                
                {% if recommendations %}
                <div class="section">
                    <div class="section-title">💡 Recomendaciones</div>
                    <div class="value">{{ recommendations }}</div>
                </div>
                {% endif %}
            </div>
            
            {% if exam_results %}
            <div class="section">
                <div class="section-title">🔬 Resultados de Exámenes</div>
                <table>
                    <thead>
                        <tr>
                            <th>Examen</th>
                            <th>Resultado</th>
                            <th>Valor Referencial</th>
                            <th>Estado</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for exam in exam_results %}
                        <tr>
                            <td>{{ exam.name }}</td>
                            <td>{{ exam.result }}</td>
                            <td>{{ exam.reference }}</td>
                            <td>
                                <span style="color: {% if exam.status == 'Normal' %}#38a169{% elif exam.status == 'Anormal' %}#dd6b20{% else %}#e53e3e{% endif %};">
                                    {{ exam.status }}
                                </span>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
            {% endif %}
            
            <div class="signature-block">
                <div class="signature-line"></div>
                <div class="doctor-name">Dr. {{ doctor_name }}</div>
                <div class="doctor-info">Médico Ocupacional</div>
                <div class="doctor-info">CMP: {{ doctor_cmp }}</div>
            </div>
            
            <div class="footer">
                <p>📍 {{ clinic_address }}</p>
                <p>📞 {{ clinic_phone }} | 📧 {{ clinic_email }}</p>
                <p>Este documento es válido únicamente con firma y sello del médico evaluador.</p>
                <p>Fecha de emisión: {{ emission_date }}</p>
                <p>Código de verificación: {{ verification_code }}</p>
                
                {% if qr_code %}
                <div class="qr-code">
                    <img src="{{ qr_code }}" alt="Código QR de verificación">
                    <p>Escanee para verificar</p>
                </div>
                {% endif %}
            </div>
        </body>
        </html>
        """
        
        # Guardar template
        template_path = self.templates_dir / "concepto_aptitud.html"
        template_path.write_text(concepto_template, encoding='utf-8')
        
        # Template para factura/boleta
        invoice_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>{{ document_type }} {{ document_number }}</title>
            <style>
                /* Estilos similares al template anterior */
                /* Se omite por brevedad pero seguiría la misma estructura */
            </style>
        </head>
        <body>
            <!-- Contenido similar estructura -->
        </body>
        </html>
        """
        
        invoice_path = self.templates_dir / "factura.html"
        invoice_path.write_text(invoice_template, encoding='utf-8')
    
    def generate_concepto_aptitud(self, data: Dict[str, Any], output_path: Optional[str] = None) -> bytes:
        """Genera PDF de concepto de aptitud"""
        # Cargar template
        template_path = self.templates_dir / "concepto_aptitud.html"
        template = jinja2.Template(template_path.read_text(encoding='utf-8'))
        
        # Renderizar HTML
        html_content = template.render(**data)
        
        # Generar PDF
        pdf_bytes = self._generate_pdf_from_html(html_content)
        
        # Guardar si se especifica path
        if output_path:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'wb') as f:
                f.write(pdf_bytes)
        
        return pdf_bytes
    
    def generate_invoice(self, data: Dict[str, Any], output_path: Optional[str] = None) -> bytes:
        """Genera PDF de factura/boleta"""
        template_path = self.templates_dir / "factura.html"
        template = jinja2.Template(template_path.read_text(encoding='utf-8'))
        
        html_content = template.render(**data)
        pdf_bytes = self._generate_pdf_from_html(html_content)
        
        if output_path:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'wb') as f:
                f.write(pdf_bytes)
        
        return pdf_bytes
    
    def generate_lab_report(self, data: Dict[str, Any], output_path: Optional[str] = None) -> bytes:
        """Genera PDF de informe de laboratorio"""
        # Template para informe de laboratorio
        lab_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>Informe de Laboratorio</title>
            <style>
                /* Estilos específicos para informe de laboratorio */
            </style>
        </head>
        <body>
            <h1>Informe de Laboratorio Clínico</h1>
            <!-- Contenido específico -->
        </body>
        </html>
        """
        
        template = jinja2.Template(lab_template)
        html_content = template.render(**data)
        pdf_bytes = self._generate_pdf_from_html(html_content)
        
        if output_path:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'wb') as f:
                f.write(pdf_bytes)
        
        return pdf_bytes
    
    def _generate_pdf_from_html(self, html_content: str) -> bytes:
        """Genera PDF desde HTML usando WeasyPrint"""
        try:
            # Configurar CSS adicional
            css = CSS(string='''
                @page {
                    margin: 2cm;
                }
                body {
                    font-family: 'Helvetica', 'Arial', sans-serif;
                }
            ''', font_config=self.font_config)
            
            # Generar PDF
            html = HTML(string=html_content)
            pdf_bytes = html.write_pdf(stylesheets=[css])
            
            return pdf_bytes
            
        except Exception as e:
            print(f"Error generando PDF: {e}")
            
            # Fallback: usar reportlab si weasyprint falla
            try:
                return self._generate_with_reportlab(html_content)
            except:
                raise Exception("No se pudo generar el PDF")
    
    def _generate_with_reportlab(self, html_content: str) -> bytes:
        """Fallback usando ReportLab"""
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        from io import BytesIO
        
        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=A4)
        
        # Configurar página
        width, height = A4
        
        # Título
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, height - 50, "Informe de Aptitud Laboral")
        
        # Pie de página
        c.setFont("Helvetica", 8)
        c.drawString(50, 30, f"Generado el: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
        
        c.save()
        
        buffer.seek(0)
        return buffer.getvalue()
    
    def generate_qr_code(self, data: str) -> str:
        """Genera código QR para verificación"""
        try:
            import qrcode
            from io import BytesIO
            import base64
            
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(data)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Convertir a base64
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            buffer.seek(0)
            
            img_str = base64.b64encode(buffer.read()).decode()
            return f"data:image/png;base64,{img_str}"
            
        except ImportError:
            print("⚠️  Biblioteca qrcode no instalada. Use: pip install qrcode[pil]")
            return ""

def generate_sample_concept():
    """Genera un concepto de aptitud de ejemplo"""
    generator = PDFGenerator()
    
    # Datos de ejemplo
    data = {
        "clinic_name": "Clínica Ocupacional Integral S.A.C.",
        "clinic_ruc": "20123456789",
        "clinic_address": "Av. Javier Prado Este 123, San Isidro, Lima",
        "clinic_phone": "01-2345678",
        "clinic_email": "info@clinicaocupacional.com",
        "clinic_logo": "",
        
        "patient_name": "María Elena Rodríguez López",
        "patient_dni": "76543210",
        "patient_birth_date": "15/06/1985",
        "patient_age": 38,
        "patient_gender": "F",
        
        "company_name": "Constructora Andina S.A.",
        "company_ruc": "20100123456",
        
        "evaluation_date": "15/01/2024",
        "evaluation_reason": "Examen pre-ingreso",
        
        "doctor_name": "Carlos García",
        "doctor_cmp": "12345",
        
        "concept": "Apto",
        "restrictions": "Uso obligatorio de protección auditiva en áreas con nivel de ruido superior a 85 dB",
        "observations": "Paciente en buenas condiciones generales. Se recomienda control anual.",
        "recommendations": "Mantener hábitos de vida saludable y realizar ejercicio regular.",
        
        "exam_results": [
            {
                "name": "Hemoglobina",
                "result": "15.1 g/dL",
                "reference": "13.5-17.5 g/dL",
                "status": "Normal"
            },
            {
                "name": "Glucosa",
                "result": "95 mg/dL",
                "reference": "70-110 mg/dL",
                "status": "Normal"
            },
            {
                "name": "Audiometría",
                "result": "Normal",
                "reference": "≤ 25 dB",
                "status": "Normal"
            }
        ],
        
        "emission_date": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "verification_code": "APT-20240115-001"
    }
    
    # Generar QR code
    verification_url = f"https://verificar.clinicaocupacional.com/{data['verification_code']}"
    data["qr_code"] = generator.generate_qr_code(verification_url)
    
    # Generar PDF
    output_dir = Path("generated_pdfs")
    output_dir.mkdir(exist_ok=True)
    
    output_path = output_dir / f"concepto_{data['patient_dni']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    
    print(f"📄 Generando concepto de aptitud para {data['patient_name']}...")
    
    pdf_bytes = generator.generate_concepto_aptitud(data, str(output_path))
    
    print(f"✅ PDF generado exitosamente: {output_path}")
    print(f"📏 Tamaño: {len(pdf_bytes) / 1024:.2f} KB")
    
    return pdf_bytes

def main():
    """Función principal"""
    print("🖨️  Generador de Documentos PDF")
    print("=" * 40)
    
    # Verificar dependencias
    try:
        import weasyprint
        print("✅ WeasyPrint instalado")
    except ImportError:
        print("❌ WeasyPrint no instalado")
        print("💡 Instale con: pip install weasyprint")
        return
    
    try:
        import jinja2
        print("✅ Jinja2 instalado")
    except ImportError:
        print("❌ Jinja2 no instalado")
        print("💡 Instale con: pip install jinja2")
        return
    
    # Generar documento de ejemplo
    print("\n📋 Generando documento de ejemplo...")
    generate_sample_concept()
    
    print("\n✨ Proceso completado")
    print("\n📁 Los documentos se guardan en: generated_pdfs/")
    print("📝 Para usar en la aplicación, importe la clase PDFGenerator")

if __name__ == "__main__":
    main()