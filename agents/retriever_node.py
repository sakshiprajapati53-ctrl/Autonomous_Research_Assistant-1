from agents.state import ResearchState
from service.vector_store import get_retriever

def retriever_node(state: ResearchState):
    retriever = get_retriever()

    if retriever is None:
        return {
            "error": "No vector database found.",
            "status": "retrieval_failed"
        }

    # First iteration:
    # Use planner-generated search queries.
    search_queries = state.get("search_queries", [])

    # Later iterations:
    # Use research gaps identified by the critic.
    research_gaps = state.get("research_gaps", [])

    if research_gaps:
        search_queries = research_gaps

    if not search_queries:
        search_queries = [state["topic"]]

    all_documents = []

    for query in search_queries:
        documents = retriever.invoke(query)
        all_documents.extend(documents)

    # Remove duplicate documents
    unique_documents = []
    seen = set()

    for doc in all_documents:
        document_key = (
            doc.metadata.get("source", "Unknown"),
            doc.metadata.get("page", "Unknown"),
            doc.page_content
        )

        if document_key not in seen:
            seen.add(document_key)
            unique_documents.append(doc)

    # Build context
    context = "\n\n".join(
        doc.page_content
        for doc in unique_documents
    )

    # Build citations
    citations = []

    for doc in unique_documents:
        source = doc.metadata.get("source", "Unknown")
        page = doc.metadata.get("page", "Unknown")

        citation = f"{source} (Page {page})"

        if citation not in citations:
            citations.append(citation)

    return {
        "documents": unique_documents,
        "context": context,
        "citations": citations
    }