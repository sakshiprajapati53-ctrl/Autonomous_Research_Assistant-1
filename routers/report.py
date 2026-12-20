import os
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool
from agents.graph import graph
from service.pdf_export import generate_pdf

router = APIRouter()
UPLOAD_FOLDER = Path("uploads")

class ReportRequest(BaseModel):
    topic: str = Field(
        min_length=3,
        max_length=500,
        description="Research topic"
    )

@router.post("/report")
async def create_report(request: ReportRequest):
    topic = request.topic.strip()
    if len(topic) < 3:
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid research topic."
        )

    # Check upload directory
    if not UPLOAD_FOLDER.is_dir():
        raise HTTPException(
            status_code=404,
            detail="Upload folder not found. Please upload a PDF first."
        )

    # Find uploaded PDF files
    pdf_files = [
        str(path.resolve())
        for path in UPLOAD_FOLDER.iterdir()
        if path.is_file() and path.suffix.lower() == ".pdf"
    ]

    if not pdf_files:
        raise HTTPException(
            status_code=404,
            detail="No uploaded PDF found. Please upload a PDF first."
        )

    # Initial graph state
    initial_state = {
        "topic": topic,
        "context": "",
        "documents": pdf_files,
        "draft": "",
        "feedback": "",
        "final_report": "",
        "citations": [],
        "error": ""
    }

    try:
        # Run autonomous research graph
        result = await run_in_threadpool(
            graph.invoke,
            initial_state
        )

        final_report = result.get("final_report", "")
        if not final_report or not str(final_report).strip():
            raise HTTPException(
                status_code=500,
                detail="Research graph did not generate a report."
            )
        citations = result.get("citations", []) or []

        # Generate PDF
        pdf_path = await run_in_threadpool(
            generate_pdf,
            topic,
            final_report,
            citations
        )

        if not os.path.isfile(pdf_path):
            raise HTTPException(
                status_code=500,
                detail="PDF generation failed."
            )

        report_filename = os.path.basename(pdf_path)
        print(f"[REPORT] Generated: {report_filename}")

        return FileResponse(
            path=pdf_path,
            filename=report_filename,
            media_type="application/pdf"
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"[REPORT ROUTER ERROR] {e}")

        raise HTTPException(
            status_code=500,
            detail="Unable to generate the research report. Check backend logs."
        )
