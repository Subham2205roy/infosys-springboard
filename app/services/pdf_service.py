"""PDF generator utility for invoices using ReportLab."""

import io
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from app.models.billing import Invoice


def generate_invoice_pdf(invoice: Invoice) -> bytes:
    """
    Renders an invoice and its line items into a styled PDF binary buffer.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
    )
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "InvoiceTitle",
        parent=styles["Heading1"],
        fontSize=24,
        leading=28,
        textColor=colors.HexColor("#1e293b"),
    )
    meta_style = ParagraphStyle(
        "MetaText",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#475569"),
    )

    elements = []

    # Title & Metadata
    elements.append(Paragraph(f"INVOICE", title_style))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(f"<b>Invoice #:</b> {invoice.invoice_number}", meta_style))
    elements.append(Paragraph(f"<b>Date:</b> {invoice.created_at.strftime('%Y-%m-%d')}", meta_style))
    elements.append(Paragraph(f"<b>Due Date:</b> {invoice.due_date.strftime('%Y-%m-%d')}", meta_style))
    elements.append(Paragraph(f"<b>Status:</b> <font color='{'#16a34a' if invoice.status.value == 'paid' else '#dc2626'}'>{invoice.status.value.upper()}</font>", meta_style))
    elements.append(Spacer(1, 16))

    # Customer info
    elements.append(Paragraph(f"<b>Billed To:</b>", meta_style))
    elements.append(Paragraph(f"{invoice.customer.name}", meta_style))
    elements.append(Paragraph(f"{invoice.customer.email}", meta_style))
    if invoice.customer.company:
        elements.append(Paragraph(f"{invoice.customer.company}", meta_style))
    elements.append(Spacer(1, 20))

    # Line items table
    table_data = [["Item Description", "Type", "Qty", "Unit Price", "Total Amount"]]
    for item in invoice.line_items:
        table_data.append([
            item.description,
            item.item_type.value,
            str(item.quantity),
            f"{invoice.currency} {item.unit_price:.2f}",
            f"{invoice.currency} {item.amount:.2f}",
        ])

    # Subtotals & Tax
    table_data.append(["", "", "", "Subtotal:", f"{invoice.currency} {invoice.subtotal:.2f}"])
    table_data.append(["", "", "", f"Tax ({(float(invoice.tax_rate)*100):.1f}%):", f"{invoice.currency} {invoice.tax:.2f}"])
    table_data.append(["", "", "", "Total Due:", f"{invoice.currency} {invoice.total_amount:.2f}"])
    if float(invoice.amount_paid) > 0:
        table_data.append(["", "", "", "Amount Paid:", f"{invoice.currency} {invoice.amount_paid:.2f}"])
    if float(invoice.amount_refunded) > 0:
        table_data.append(["", "", "", "Amount Refunded:", f"{invoice.currency} {invoice.amount_refunded:.2f}"])

    item_table = Table(table_data, colWidths=[200, 90, 45, 95, 100])
    item_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ("GRID", (0, 0), (-1, len(invoice.line_items)), 0.5, colors.HexColor("#cbd5e1")),
        ("FONTNAME", (3, len(invoice.line_items) + 1), (-1, -1), "Helvetica-Bold"),
    ]))

    elements.append(item_table)
    elements.append(Spacer(1, 30))
    elements.append(Paragraph("Thank you for your business! Please remit payment by the due date.", meta_style))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
