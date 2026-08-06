from fastapi import APIRouter
from fastapi.responses import FileResponse
from pydantic import BaseModel
from agents.graph import graph
from service.pdf_export import generate_pdf

router = APIRouter()

class ReportRequest(BaseModel):
    topic : str

@router.post("/report")

async def create_report(request: ReportRequest):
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

    pdf_path = generate_pdf(
        request.topic,
        result["final_report"],
        result["citations"]
    )

    return FileResponse(
        path=pdf_path,
        filename="research_report.pdf",
        media_type="application/pdf"
    )