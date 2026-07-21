from agents.state import ResearchState
from service.vector_store import get_retriever

def retriever_node(state: ResearchState):
    topic = state["topic"]
    retriever = get_retriever()

    if retriever is None:
        return {"error": "No vector database found."}

    documents = retriever.invoke(topic)
    context = "\n\n".join(
        doc.page_content for doc in documents
    )

    citations = []

    for doc in documents:
        source = doc.metadata.get("source", "Unknown")
        page = doc.metadata.get("page", "Unknown")
        citations.append(
            f"{source} (Page {page})"
        )

    return {
        "documents": documents,
        "context": context,
        "citations": citations
    }