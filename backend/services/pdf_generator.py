"""PDF report generator for doctor summaries."""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from io import BytesIO
from typing import Dict, Any, List
from datetime import datetime


def generate_patient_summary_pdf(patient: Dict, reports: List[Dict], timeline: Dict) -> BytesIO:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('CustomTitle', parent=styles['Title'], fontSize=18, textColor=colors.HexColor('#1a365d'), spaceAfter=20)
    heading_style = ParagraphStyle('CustomHeading', parent=styles['Heading2'], fontSize=14, textColor=colors.HexColor('#2d3748'), spaceBefore=15, spaceAfter=10)
    normal_style = styles['Normal']

    elements = []
    elements.append(Paragraph("Medical Report - Patient Summary", title_style))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y')}", normal_style))
    elements.append(Spacer(1, 12))

    # Patient info
    elements.append(Paragraph("Patient Information", heading_style))
    info_data = [
        ["Name:", patient.get("name", "N/A")],
        ["Email:", patient.get("email", "N/A")],
        ["Age:", str(patient.get("age", "N/A"))],
        ["Gender:", patient.get("gender", "N/A").title()],
        ["Total Reports:", str(len(reports))],
    ]
    t = Table(info_data, colWidths=[120, 350])
    t.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#4a5568')),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 15))

    # Key findings from latest report
    entries = timeline.get("entries", [])
    if entries:
        latest = entries[0]
        elements.append(Paragraph("Latest Report Findings", heading_style))
        elements.append(Paragraph(f"Date: {latest.get('date', 'N/A')}", normal_style))
        elements.append(Paragraph(f"Summary: {latest.get('summary', 'N/A')}", normal_style))
        elements.append(Spacer(1, 8))

        diseases = latest.get("diseases", [])
        if diseases:
            elements.append(Paragraph(f"Diagnoses: {', '.join(diseases)}", normal_style))

        # Anomalies
        anomalies = latest.get("anomalies", [])
        critical = [a for a in anomalies if a.get("status") == "critical"]
        warnings = [a for a in anomalies if a.get("status") == "warning"]

        if critical:
            elements.append(Spacer(1, 8))
            elements.append(Paragraph("⚠ Critical Alerts", heading_style))
            for a in critical:
                elements.append(Paragraph(f"• {a.get('message', '')}", normal_style))

        if warnings:
            elements.append(Spacer(1, 8))
            elements.append(Paragraph("⚡ Warnings", heading_style))
            for a in warnings:
                elements.append(Paragraph(f"• {a.get('message', '')}", normal_style))

    # Medications across all reports
    all_meds = set()
    for entry in entries:
        all_meds.update(entry.get("medicines", []))
    if all_meds:
        elements.append(Spacer(1, 10))
        elements.append(Paragraph("Medications History", heading_style))
        for med in sorted(all_meds):
            elements.append(Paragraph(f"• {med}", normal_style))

    # Timeline summary
    if entries:
        elements.append(Spacer(1, 10))
        elements.append(Paragraph("Health Timeline", heading_style))
        tl_data = [["Date", "Status", "Summary"]]
        for entry in entries[:10]:
            tl_data.append([entry.get("date", "N/A"), entry.get("status", "normal").upper(), entry.get("summary", "")[:60]])
        tl = Table(tl_data, colWidths=[90, 80, 300])
        tl.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d3748')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f7fafc')]),
        ]))
        elements.append(tl)

    elements.append(Spacer(1, 20))
    elements.append(Paragraph("— End of Report —", ParagraphStyle('Center', parent=normal_style, alignment=1, textColor=colors.grey)))

    doc.build(elements)
    buffer.seek(0)
    return buffer
