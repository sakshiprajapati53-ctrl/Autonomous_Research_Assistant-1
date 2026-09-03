from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from agents.graph import graph
import os

router = APIRouter()

UPLOAD_FOLDER = "uploads"


class ResearchRequest(BaseModel):
    topic: str


@router.post("/research")
async def research(request: ResearchRequest):

    # Check uploads folder
    if not os.path.exists(UPLOAD_FOLDER):
        raise HTTPException(
            status_code=400,
            detail="No uploaded documents found."
        )

    # Get uploaded PDF files
    pdf_files = [
        os.path.join(UPLOAD_FOLDER, file)
        for file in os.listdir(UPLOAD_FOLDER)
        if file.lower().endswith(".pdf")
    ]

    if not pdf_files:
        raise HTTPException(
            status_code=400,
            detail="Please upload at least one PDF first."
        )

    # Run agent graph
    result = graph.invoke(
        {
            "topic": request.topic,
            "context": "",
            "documents": pdf_files,
            "draft": "",
            "feedback": "",
            "final_report": "",
            "citations": [],
            "error": ""
        }
    )

    return {
        "topic": request.topic,
        "report": result["final_report"],
        "citations": result["citations"]
    }