from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import io
from datetime import datetime


def generate_report_pdf(state: dict) -> bytes:
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#1a3c5e"),
        spaceAfter=6,
        alignment=TA_CENTER
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=11,
        textColor=colors.gray,
        spaceAfter=20,
        alignment=TA_CENTER
    )

    section_style = ParagraphStyle(
        "Section",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#1a3c5e"),
        spaceBefore=16,
        spaceAfter=8,
        borderPad=4,
    )

    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=10,
        leading=16,
        spaceAfter=6,
        textColor=colors.HexColor("#333333")
    )

    disclaimer_style = ParagraphStyle(
        "Disclaimer",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.red,
        alignment=TA_CENTER,
        spaceBefore=20,
        spaceAfter=6
    )

    elements = []

    # Header
    elements.append(Paragraph("🏥 Medical Consultation Report", title_style))
    elements.append(Paragraph(
        f"Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}",
        subtitle_style
    ))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1a3c5e")))
    elements.append(Spacer(1, 0.5*cm))

    # Diagnostic Summary
    elements.append(Paragraph("📊 Diagnostic Summary", section_style))
    summary = state.get("diagnostic_summary", "N/A").strip()
    for line in summary.split("\n"):
        if line.strip():
            elements.append(Paragraph(line.strip(), body_style))
    elements.append(Spacer(1, 0.3*cm))

    # Interim Recommendation
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.lightgrey))
    elements.append(Paragraph("💊 Interim Recommendation", section_style))
    interim = state.get("interim_care", "N/A").strip()
    for line in interim.split("\n"):
        if line.strip():
            elements.append(Paragraph(f"• {line.strip()}" if not line.strip().startswith("-") else line.strip(), body_style))
    elements.append(Spacer(1, 0.3*cm))

    # Physician Recommendation
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.lightgrey))
    elements.append(Paragraph("👨‍⚕️ Physician Recommendation", section_style))
    treatment = state.get("physician_treatment", "N/A").strip()
    for line in treatment.split("\n"):
        if line.strip():
            elements.append(Paragraph(line.strip(), body_style))
    elements.append(Spacer(1, 0.3*cm))

    # Patient Answers
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.lightgrey))
    elements.append(Paragraph("🗂️ Patient Answers", section_style))
    questions = [
        "What symptoms do you have?",
        "How long have you had these symptoms?",
        "Do you have fever?",
        "Do you have breathing difficulties?",
        "Are you taking any medications?"
    ]
    answers = state.get("patient_answers", [])
    for i, q in enumerate(questions):
        answer = answers[i] if i < len(answers) else "N/A"
        elements.append(Paragraph(f"<b>Q{i+1}: {q}</b>", body_style))
        elements.append(Paragraph(f"→ {answer}", body_style))
        elements.append(Spacer(1, 0.1*cm))

    # Disclaimer
    elements.append(Spacer(1, 0.5*cm))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.red))
    elements.append(Paragraph(
        "⚠️ DISCLAIMER: This system does not replace a medical consultation. "
        "Always consult a licensed medical professional for diagnosis and treatment.",
        disclaimer_style
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer.read()