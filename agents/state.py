from langgraph.graph import MessagesState
from typing import Optional
from langchain_core.documents import Document

class ResearchState(MessagesState):
    # Existing fields
    topic: str
    context: Optional[str]
    documents: list[Document]
    draft: str
    feedback: str
    final_report: str
    citations: list[str]
    error: Optional[str]

    # Planner fields
    research_plan: list[str]
    search_queries: list[str]
    research_objectives: list[str]

    # web research
    web_results: list[dict]

    # Academic research
    academic_results: list[dict]

    #evidence
    evidence: str

    # source evaluation
    source_evaluation : str

    # research gap 
    gap_analysis: str

    # Research workflow fields
    research_gaps: list[str]
    needs_more_research: bool
    iteration: int

    # Citation
    citation_mapping: str

    # Workflow status
    status: str