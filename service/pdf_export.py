from reportlab.platypus import (SimpleDocTemplate,Paragraph,Spacer)
import os
from reportlab.lib.styles import getSampleStyleSheet
REPORT = "reports"

os.makedirs(REPORT,exist_ok=True)

def generate_pdf(topic,report,citations):
    filename = f"{topic.replace(' ','_')}.pdf"
    filepath = os.path.join(REPORT,filename)
    styles = getSampleStyleSheet()
    docs = SimpleDocTemplate(filepath)

    story = []
    story.append(Paragraph(f"<b>{topic}</b>",styles["Tiltle"]))
    story.append(Spacer(1,20))
    story.append(Paragraph(report.replace("\n","<b/>"), styles["BodyText"]))
    story.append(Spacer(1,20))
    story.append(
        Paragraph("<b>Citations</b>", styles["Heading2"])
    )

    for citation in citations:

        story.append(Paragraph(citation, styles["BodyText"]))

    docs.build(story)
    return filepath
