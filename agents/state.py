from langgraph.graph import MessagesState
from typing import Optional
from langchain_core.documents import Document

class ResearchState(MessagesState):
    # Existing fields
    topic: str
    context: Optional[str] # addtional information about research
    documents: list[Document] #uploaded and retrived documents
    draft: str 
    feedback: str #reviewer suggestions
    final_report: str
    citations: list[str] #- references used in the report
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
    citation_mapping: str # connects research claim with references
    # Workflow status
    status: str # traks worflow