from fastapi import APIRouter
from pydantic import BaseModel
from agents.graph import graph

router = APIRouter()
class ResearchRequest(BaseModel):
    topic: str

@router.post("/research")
async def research(request: ResearchRequest):

    result = graph.invoke(
        {
            "topic": request.topic,
            "context": "",
            "documents": [],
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