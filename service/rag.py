from service.llm import invoke_llm
from service.vector_store import get_retriever

def generate_report(question: str):
    """Generate a research report using documents stored in FAISS"""

    if not question or not question.strip():
        return "Please enter a valid research question"
    retriever = get_retriever()
    if retriever is None:
        return "No vector database found. Please upload and process PDF documents first"

    try:
        docs = retriever.invoke(question)

        if not docs:
            return "No relevant documents found for this question"

        context = "\n\n".join(
            doc.page_content for doc in docs
            if doc.page_content
        )

        if not context.strip():
            return "Retrieved documents contain no readable text"

        prompt = f"""
You are a professional research assistant.
Generate a research report using ONLY the provided context.

Research Question:
{question}

Retrieved Context:
{context}

Instructions:
1. Do not invent facts, statistics, or references.
2. Use only information available in the context.
3. Mention when sufficient information is unavailable.
4. Organize the report clearly.

Report Structure:
1. Introduction
2. Background
3. Main Discussion
4. Key Findings
5. Challenges
6. Conclusion
"""
        response = invoke_llm("research", prompt)
        return response.content

    except Exception as e:
        print(f"RAG report generation error: {e}")
        return f"Unable to generate report: {str(e)}"
