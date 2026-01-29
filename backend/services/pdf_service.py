from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from io import BytesIO
import base64
from datetime import datetime
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class PDFService:
    """Generate PDF documents for prescriptions and invoices."""
    
    @staticmethod
    def generate_prescription_pdf(prescription_data: Dict) -> str:
        """Generate prescription PDF and return as base64 string."""
        try:
            buffer = BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
            elements = []
            styles = getSampleStyleSheet()
            
            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#2563eb'),
                spaceAfter=30,
                alignment=1  # Center
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#1e40af'),
                spaceAfter=12
            )
            
            # Header
            elements.append(Paragraph("VaidyaSahayak", title_style))
            elements.append(Paragraph("Digital Hospital", styles['Normal']))
            elements.append(Spacer(1, 0.3*inch))
            
            # Prescription title
            elements.append(Paragraph("MEDICAL PRESCRIPTION", heading_style))
            elements.append(Spacer(1, 0.2*inch))
            
            # Doctor information
            doctor_info = f"""
            <b>Dr. {prescription_data['doctor_name']}</b><br/>
            {prescription_data['doctor_qualification']}<br/>
            Specialization: {prescription_data.get('doctor_specialization', 'N/A')}<br/>
            Medical Council No: {prescription_data.get('medical_council_number', 'N/A')}
            """
            elements.append(Paragraph(doctor_info, styles['Normal']))
            elements.append(Spacer(1, 0.2*inch))
            
            # Patient information
            patient_info = f"""
            <b>Patient Name:</b> {prescription_data['patient_name']}<br/>
            <b>Date:</b> {prescription_data['date']}<br/>
            <b>Prescription ID:</b> {prescription_data['prescription_id']}
            """
            elements.append(Paragraph(patient_info, styles['Normal']))
            elements.append(Spacer(1, 0.3*inch))
            
            # Diagnosis
            if prescription_data.get('diagnosis'):
                elements.append(Paragraph("Diagnosis:", heading_style))
                elements.append(Paragraph(prescription_data['diagnosis'], styles['Normal']))
                elements.append(Spacer(1, 0.2*inch))
            
            # Medicines table
            elements.append(Paragraph("Prescribed Medicines:", heading_style))
            
            medicine_data = [['Medicine', 'Dosage', 'Frequency', 'Duration', 'Instructions']]
            for med in prescription_data['medicines']:
                medicine_data.append([
                    med['name'],
                    med['dosage'],
                    med['frequency'],
                    med['duration'],
                    med.get('instructions', '-')
                ])
            
            medicine_table = Table(medicine_data, colWidths=[2*inch, 1*inch, 1*inch, 1*inch, 1.5*inch])
            medicine_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563eb')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ]))
            
            elements.append(medicine_table)
            elements.append(Spacer(1, 0.3*inch))
            
            # Additional notes
            if prescription_data.get('notes'):
                elements.append(Paragraph("Additional Notes:", heading_style))
                elements.append(Paragraph(prescription_data['notes'], styles['Normal']))
                elements.append(Spacer(1, 0.3*inch))
            
            # Disclaimer
            disclaimer = """
            <b>IMPORTANT DISCLAIMER:</b><br/>
            This is a digital prescription. Please follow the prescribed dosage strictly. 
            Do not self-medicate. In case of any adverse effects, contact your doctor immediately.
            """
            elements.append(Paragraph(disclaimer, styles['Normal']))
            elements.append(Spacer(1, 0.3*inch))
            
            # Signature
            signature = f"""
            <br/><br/>
            _________________________<br/>
            Dr. {prescription_data['doctor_name']}<br/>
            Digital Signature<br/>
            Date: {prescription_data['date']}
            """
            elements.append(Paragraph(signature, styles['Normal']))
            
            # Build PDF
            doc.build(elements)
            
            # Get PDF bytes and encode to base64
            pdf_bytes = buffer.getvalue()
            buffer.close()
            
            pdf_base64 = base64.b64encode(pdf_bytes).decode('utf-8')
            logger.info(f"Generated prescription PDF for patient {prescription_data['patient_name']}")
            
            return pdf_base64
            
        except Exception as e:
            logger.error(f"Error generating prescription PDF: {str(e)}")
            raise
    
    @staticmethod
    def generate_invoice_pdf(payment_data: Dict) -> str:
        """Generate payment invoice PDF and return as base64 string."""
        try:
            buffer = BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
            elements = []
            styles = getSampleStyleSheet()
            
            # Header
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#2563eb'),
                spaceAfter=30,
                alignment=1
            )
            
            elements.append(Paragraph("VaidyaSahayak", title_style))
            elements.append(Paragraph("Payment Invoice", styles['Heading2']))
            elements.append(Spacer(1, 0.3*inch))
            
            # Invoice details
            invoice_info = f"""
            <b>Invoice Number:</b> {payment_data['invoice_number']}<br/>
            <b>Date:</b> {payment_data['date']}<br/>
            <b>Payment ID:</b> {payment_data['payment_id']}<br/>
            <b>Status:</b> {payment_data['status']}
            """
            elements.append(Paragraph(invoice_info, styles['Normal']))
            elements.append(Spacer(1, 0.3*inch))
            
            # Patient details
            patient_info = f"""
            <b>Patient Name:</b> {payment_data['patient_name']}<br/>
            <b>Phone:</b> {payment_data['patient_phone']}
            """
            elements.append(Paragraph(patient_info, styles['Normal']))
            elements.append(Spacer(1, 0.3*inch))
            
            # Service details
            service_data = [
                ['Description', 'Type', 'Amount'],
                [
                    f"Consultation with Dr. {payment_data['doctor_name']}",
                    payment_data['consultation_type'],
                    f"₹{payment_data['amount']:.2f}"
                ]
            ]
            
            service_table = Table(service_data, colWidths=[3*inch, 1.5*inch, 1.5*inch])
            service_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563eb')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            
            elements.append(service_table)
            elements.append(Spacer(1, 0.3*inch))
            
            # Total
            total_text = f"<b>Total Amount Paid: ₹{payment_data['amount']:.2f}</b>"
            elements.append(Paragraph(total_text, styles['Heading2']))
            elements.append(Spacer(1, 0.5*inch))
            
            # Footer
            footer = """
            Thank you for using VaidyaSahayak!<br/>
            For any queries, please contact support@vaidyasahayak.com
            """
            elements.append(Paragraph(footer, styles['Normal']))
            
            # Build PDF
            doc.build(elements)
            
            # Get PDF bytes and encode to base64
            pdf_bytes = buffer.getvalue()
            buffer.close()
            
            pdf_base64 = base64.b64encode(pdf_bytes).decode('utf-8')
            logger.info(f"Generated invoice PDF: {payment_data['invoice_number']}")
            
            return pdf_base64
            
        except Exception as e:
            logger.error(f"Error generating invoice PDF: {str(e)}")
            raise

# Global instance
pdf_service = PDFService()
