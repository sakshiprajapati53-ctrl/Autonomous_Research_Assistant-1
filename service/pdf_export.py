import os
import re
import html
from xml.sax.saxutils import escape
from reportlab.platypus import (SimpleDocTemplate,Paragraph,Spacer,PageBreak,HRFlowable)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import inch

REPORT_DIR = "reports"
os.makedirs(REPORT_DIR, exist_ok=True)

def clean_filename(topic):
    """Create a safe PDF filename."""
    filename = re.sub(r'[\\/*?:"<>|]', "", topic)
    filename = re.sub(r"\s+", "_", filename.strip())
    return filename[:100] or "research_report"


def format_markdown_line(line, styles):
    """Convert basic Markdown formatting into ReportLab paragraphs."""
    line = line.strip()
    if not line:
        return None
    # Headings
    if line.startswith("### "):
        return Paragraph(
            escape(line[4:]),
            styles["Heading3"]
        )

    if line.startswith("## "):
        return Paragraph(
            escape(line[3:]),
            styles["Heading2"]
        )

    if line.startswith("# "):
        return Paragraph(
            escape(line[2:]),
            styles["Heading1"]
        )

    # Horizontal separator
    if line in ("---", "***", "___"):
        return HRFlowable(width="100%", thickness=0.5)

    # Bullet points
    if line.startswith(("- ", "* ")):
        text = escape(line[2:])
        return Paragraph(
            f"&bull; {text}",
            styles["BodyText"]
        )

    # Numbered points
    if re.match(r"^\d+\.\s", line):
        return Paragraph(
            escape(line),
            styles["BodyText"]
        )

    # Basic bold formatting
    line = re.sub(
        r"\*\*(.*?)\*\*",
        r"<b>\1</b>",
        escape(line)
    )
    return Paragraph(line, styles["BodyText"])

def generate_pdf(topic, report, citations=None):
    """Generate a formatted PDF research report."""

    if not topic or not topic.strip():
        raise ValueError("Research topic cannot be empty.")

    if not report or not report.strip():
        raise ValueError("Research report cannot be empty.")

    filename = clean_filename(topic) + ".pdf"
    filepath = os.path.join(REPORT_DIR, filename)
    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="ReportTitle",
            parent=styles["Title"],
            alignment=TA_CENTER,
            fontSize=20,
            leading=26,
            spaceAfter=20
        )
    )
    styles.add(
        ParagraphStyle(
            name="ReportBody",
            parent=styles["BodyText"],
            fontSize=10,
            leading=15,
            spaceAfter=8
        )
    )

    document = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        rightMargin=0.7 * inch,
        leftMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch
    )

    story = []
    story.append(
        Paragraph(escape(topic), styles["ReportTitle"])
    )

    story.append(Spacer(1, 15))
    for line in report.splitlines():
        element = format_markdown_line(line, styles)

        if element is not None:
            story.append(element)

    # Optional additional citations
    if citations:
        story.append(Spacer(1, 15))
        story.append(
            Paragraph("Additional Citations", styles["Heading2"])
        )

        for citation in citations:
            story.append(
                Paragraph(
                    escape(str(citation)),
                    styles["ReportBody"]
                )
            )

    def add_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 9)
        canvas.drawRightString(
            A4[0] - 0.7 * inch,
            0.4 * inch,
            f"Page {doc.page}"
        )
        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    print(f"[PDF EXPORT] Report generated: {filepath}")
    return filepath
