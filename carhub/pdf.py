from datetime import datetime
from pathlib import Path

from flask import current_app
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_invoice_pdf(transaction) -> str:
    pdf_dir = Path(current_app.config["PDF_FOLDER"])
    pdf_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{transaction.invoice_no}.pdf"
    absolute_path = pdf_dir / filename

    styles = getSampleStyleSheet()
    document = SimpleDocTemplate(
        str(absolute_path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    buyer = transaction.buyer
    car = transaction.car
    invoice_rows = [
        ["Invoice ID", transaction.invoice_no],
        ["Customer Name", buyer.name],
        ["Phone", buyer.phone],
        ["Car Details", f"{car.year} {car.brand} {car.model} - {car.title}"],
        ["Registration No", car.registration_no or "N/A"],
        ["Price", f"INR {float(transaction.sale_price):,.2f}"],
        ["Payment Status", transaction.payment_status.title()],
        ["Date", transaction.sold_at.strftime("%d %b %Y")],
    ]

    details_table = Table(invoice_rows, colWidths=[45 * mm, 115 * mm])
    details_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f1f5f9")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#111827")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )

    story = [
        Paragraph("CarHub Pro", styles["Title"]),
        Paragraph("Second-Hand Car Sales Invoice", styles["Heading2"]),
        Spacer(1, 10),
        Paragraph(f"Generated on {datetime.utcnow().strftime('%d %b %Y, %I:%M %p UTC')}", styles["Normal"]),
        Spacer(1, 16),
        details_table,
        Spacer(1, 20),
        Paragraph("This invoice was generated automatically after transaction completion.", styles["Italic"]),
    ]

    document.build(story)
    return f"pdfs/{filename}"
