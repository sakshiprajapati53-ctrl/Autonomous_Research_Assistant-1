from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from agents.graph import graph
from service.pdf_export import generate_pdf
import os

router = APIRouter()
UPLOAD_FOLDER = "uploads"

class ReportRequest(BaseModel):
    topic: str


@router.post("/report")
async def create_report(request: ReportRequest):

    # -------------------------------------------------
    # Find uploaded PDF
    # -------------------------------------------------

    if not os.path.exists(UPLOAD_FOLDER):
        raise HTTPException(
            status_code=404,
            detail="Upload folder not found."
        )

    pdf_files = [
        file
        for file in os.listdir(UPLOAD_FOLDER)
        if file.lower().endswith(".pdf")
    ]

    if not pdf_files:
        raise HTTPException(
            status_code=404,
            detail="No uploaded PDF found."
        )

    # First uploaded PDF
    uploaded_filename = pdf_files[0]

    # Remove .pdf
    base_name = os.path.splitext(uploaded_filename)[0]

    # Example:
    # Atomic Habits.pdf
    #       ↓
    # Atomic Habits_report.pdf

    report_filename = f"{base_name}_report.pdf"


    # -------------------------------------------------
    # Run research graph
    # -------------------------------------------------

    result = graph.invoke({
        "topic": request.topic,
        "context": "",
        "documents": [],
        "draft": "",
        "feedback": "",
        "final_report": "",
        "citations": [],
        "error": ""
    })


    # -------------------------------------------------
    # Generate report PDF
    # -------------------------------------------------

    pdf_path = generate_pdf(
        request.topic,
        result["final_report"],
        result["citations"]
    )


    # -------------------------------------------------
    # Rename generated PDF
    # -------------------------------------------------

    report_directory = os.path.dirname(pdf_path)

    final_pdf_path = os.path.join(
        report_directory,
        report_filename
    )

    os.replace(
        pdf_path,
        final_pdf_path
    )


    # -------------------------------------------------
    # Return PDF
    # -------------------------------------------------

    return FileResponse(
        path=final_pdf_path,
        filename=report_filename,
        media_type="application/pdf"
    )