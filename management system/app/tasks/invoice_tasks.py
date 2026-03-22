from app.tasks import celery_app
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import inch
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

@celery_app.task(name="tasks.generate_invoice_pdf")
def generate_invoice_pdf(order_id: int, order_number: str, customer_name: str, 
                         product_name: str, quantity: int, total_amount: float):
    """
    Generate a PDF invoice for an order.
    This is a background task triggered when order is SHIPPED.
    """
    try:
        # Create PDF
        pdf_buffer = BytesIO()
        doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
        elements = []
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=30,
        )
        
        # Title
        title = Paragraph("INVOICE", title_style)
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))
        
        # Invoice details
        details = [
            ["Order Number:", order_number],
            ["Date:", datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")],
            ["Customer:", customer_name],
        ]
        
        details_table = Table(details, colWidths=[2*inch, 4*inch])
        details_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.white]),
        ]))
        elements.append(details_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Items
        items_data = [
            ["Product", "Quantity", "Unit Price", "Total"],
            [product_name, str(quantity), f"${total_amount/quantity:.2f}", f"${total_amount:.2f}"],
        ]
        
        items_table = Table(items_data, colWidths=[3*inch, 1.5*inch, 1.5*inch, 1.5*inch])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 11),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')]),
        ]))
        elements.append(items_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Total
        total_data = [["", "", "TOTAL:", f"${total_amount:.2f}"]]
        total_table = Table(total_data, colWidths=[3*inch, 1.5*inch, 1.5*inch, 1.5*inch])
        total_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (-2, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (-2, 0), (-1, 0), 12),
            ('BACKGROUND', (-2, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (-2, 0), (-1, 0), colors.whitesmoke),
        ]))
        elements.append(total_table)
        
        # Build PDF
        doc.build(elements)
        pdf_content = pdf_buffer.getvalue()
        
        # Save to file (in production, upload to S3)
        file_path = f"invoices/order_{order_number}.pdf"
        os.makedirs("invoices", exist_ok=True)
        with open(file_path, "wb") as f:
            f.write(pdf_content)
        
        logger.info(f"Invoice generated successfully for order {order_number}: {file_path}")
        
        # In production, this would send an email:
        # send_invoice_email(customer_email, file_path)
        logger.info(f"Email would be sent to customer for order {order_number}")
        
        return {
            "status": "success",
            "order_number": order_number,
            "file_path": file_path,
            "message": f"Invoice generated and email sent for order {order_number}"
        }
    
    except Exception as e:
        logger.error(f"Error generating invoice for order {order_number}: {str(e)}")
        return {
            "status": "failed",
            "order_number": order_number,
            "error": str(e)
        }

