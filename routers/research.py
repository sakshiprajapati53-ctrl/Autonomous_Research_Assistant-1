import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool
from agents.graph import graph

router = APIRouter()
UPLOAD_FOLDER = "uploads"

class ResearchRequest(BaseModel):
    topic: str = Field(
        min_length=3,
        max_length=500,
        description="Research topic"
    )

@router.post("/research")
async def research(request: ResearchRequest):
    topic = request.topic.strip()
    if len(topic) < 3:
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid research topic."
        )

    # Check upload directory
    if not os.path.isdir(UPLOAD_FOLDER):
        raise HTTPException(
            status_code=400,
            detail="No uploaded documents found. Please upload a PDF first."
        )

    # Find uploaded PDFs
    pdf_files = [
        os.path.join(UPLOAD_FOLDER, filename)
        for filename in os.listdir(UPLOAD_FOLDER)
        if filename.lower().endswith(".pdf")
        and os.path.isfile(os.path.join(UPLOAD_FOLDER, filename))
    ]

    if not pdf_files:
        raise HTTPException(
            status_code=400,
            detail="Please upload at least one PDF first."
        )

    # Initial research state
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
        # Execute graph without blocking the async event loop
        result = await run_in_threadpool(
            graph.invoke,
            initial_state
        )

        final_report = result.get("final_report", "")

        if not final_report or not str(final_report).strip():
            raise HTTPException(
                status_code=500,
                detail="Research completed without generating a report."
            )

        return {
            "topic": topic,
            "report": final_report,
            "citations": result.get("citations", [])
        }

    except HTTPException:
        raise

    except Exception as e:
        print(f"[RESEARCH ROUTER ERROR] {e}")

        raise HTTPException(
            status_code=500,
            detail="Research generation failed. Please check the backend logs."
        )
