from langgraph.graph import MessagesState
from typing import Optional
from langchain_core.documents import Document

class ResearchState(MessagesState):
    topic: str
    context: Optional[str]
    documents: list[Document]
    draft: str
    feedback: str
    final_report: str
    citations: list[str]
    error: Optional[str]