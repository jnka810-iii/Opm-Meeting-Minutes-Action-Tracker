"""
PDF generation module for OpmMeet-AI application.
Creates professional meeting minutes PDFs using ReportLab.
"""

import os
from datetime import datetime
from flask import current_app
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from xml.sax.saxutils import escape
from app.models import thai_date, sentiment_th

# Helvetica has no Thai glyphs; register the first Thai-capable TTF found.
FONT, FONT_BOLD = "Helvetica", "Helvetica-Bold"
for regular, bold in [
    ("C:/Windows/Fonts/tahoma.ttf", "C:/Windows/Fonts/tahomabd.ttf"),
    ("/usr/share/fonts/truetype/tlwg/Garuda.ttf", "/usr/share/fonts/truetype/tlwg/Garuda-Bold.ttf"),
    ("/usr/share/fonts/truetype/noto/NotoSansThai-Regular.ttf", "/usr/share/fonts/truetype/noto/NotoSansThai-Bold.ttf"),
]:
    if os.path.exists(regular) and os.path.exists(bold):
        pdfmetrics.registerFont(TTFont("ThaiFont", regular))
        pdfmetrics.registerFont(TTFont("ThaiFont-Bold", bold))
        FONT, FONT_BOLD = "ThaiFont", "ThaiFont-Bold"
        break


def create_meeting_minutes_pdf(meeting, output_path=None):
    # ...
    if not output_path:
        safe_title = "".join(
            c for c in meeting.title if c.isalnum() or c in (" ", "-", "_")
        ).rstrip()
        date_str = meeting.date_created.strftime("%Y%m%d_%H%M")
        filename = f"meeting_minutes_{safe_title}_{date_str}.pdf".replace(" ", "_")
        # Use absolute path from current_app config or static folder
        output_path = os.path.join(
            current_app.root_path, "static", "downloads", filename
        )

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    # ...

    # Create the PDF document
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72,
    )

    # Container for the 'Flowable' objects
    story = []

    # Get styles
    styles = getSampleStyleSheet()

    # Create custom styles
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=20,
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#4a154b"),  # Brand aubergine
        fontName=FONT_BOLD,
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=14,
        spaceAfter=12,
        spaceBefore=20,
        textColor=colors.HexColor("#4a154b"),
        fontName=FONT_BOLD,
    )

    body_style = ParagraphStyle(
        "CustomBody", parent=styles["Normal"], fontSize=11, spaceAfter=6, leftIndent=20, fontName=FONT
    )

    # Add title
    title = Paragraph("รายงานการประชุม", title_style)
    story.append(title)
    story.append(Spacer(1, 12))

    # Add meeting details header
    meeting_info = [
        ["ชื่อการประชุม", meeting.title],
        ["วันเวลา", thai_date(meeting.date_created)],
        ["ออกรายงานเมื่อ", thai_date(datetime.utcnow())],
        [
            "บรรยากาศ",
            sentiment_th(meeting.sentiment),
        ],  # Handle potential missing attr
        ["คำสำคัญ", ", ".join(meeting.get_keywords()[:5])],  # Limit to 5 keywords
    ]

    cell = ParagraphStyle("Cell", parent=styles["Normal"], fontName=FONT, fontSize=10, leading=14)
    meeting_info = [[k, Paragraph(escape(str(v or "")), cell)] for k, v in meeting_info]
    meeting_table = Table(meeting_info, colWidths=[2 * inch, 4 * inch])
    meeting_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f4ede4")),
                ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#4a154b")),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("FONTNAME", (0, 0), (0, -1), FONT_BOLD),
                ("FONTNAME", (1, 0), (1, -1), FONT),
                ("FONTSIZE", (0, 0), (-1, -1), 11),
                ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#e6e6e6")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                # Value column stays white; the cream label column is the
                # treatment here. A ROWBACKGROUNDS command would be applied
                # after BACKGROUND and repaint over it.
                ("BACKGROUND", (1, 0), (1, -1), colors.white),
            ]
        )
    )

    story.append(meeting_table)
    story.append(Spacer(1, 30))

    # Add meeting summary
    if meeting.get_summary():
        story.append(Paragraph("สรุปประเด็นสำคัญ", heading_style))
        for point in meeting.get_summary():
            bullet_point = Paragraph(f"• {escape(str(point))}", body_style)
            story.append(bullet_point)
        story.append(Spacer(1, 20))

    # Add action items
    if meeting.get_action_items():
        story.append(Paragraph("งานที่ต้องทำต่อ", heading_style))

        # Create action items table
        action_data = [["งาน", "ผู้รับผิดชอบ", "กำหนดส่ง"]]

        for item in meeting.get_action_items():
            action_data.append(
                [
                    Paragraph(escape(str(item.get(k) or "N/A")), cell)
                    for k in ("task", "owner", "deadline")
                ]
            )

        action_table = Table(action_data, colWidths=[3 * inch, 1.5 * inch, 1.5 * inch])
        action_table.setStyle(
            TableStyle(
                [
                    # Header row styling
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4a154b")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                    ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
                    ("FONTNAME", (0, 1), (-1, -1), FONT),
                    ("FONTSIZE", (0, 0), (-1, -1), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                    ("BACKGROUND", (0, 1), (-1, -1), colors.white),
                    ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#e6e6e6")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#f9f0ff")],
                    ),
                ]
            )
        )

        story.append(action_table)
        story.append(Spacer(1, 20))

    # Add key decisions
    if meeting.get_decisions():
        story.append(Paragraph("มติที่ประชุม", heading_style))
        for decision in meeting.get_decisions():
            decision_point = Paragraph(f"• {escape(str(decision))}", body_style)
            story.append(decision_point)
        story.append(Spacer(1, 20))

    # Add footer information
    story.append(Spacer(1, 30))
    footer_style = ParagraphStyle(
        "Footer",
        parent=styles["Normal"],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.grey,
        fontName=FONT,
    )

    footer_text = "จัดทำโดย OpmMeet-AI - ระบบสรุปรายงานการประชุมด้วย AI"
    story.append(Paragraph(footer_text, footer_style))

    # Build the PDF
    doc.build(story)

    return output_path


def create_downloads_directory():
    """Ensure the downloads directory exists for PDF files."""
    download_path = os.path.join("static", "downloads")
    os.makedirs(download_path, exist_ok=True)
    return download_path
