from langchain_core.prompts import ChatPromptTemplate
from service.llm import llm
from service.vector_store import get_retriever

def generate_report(question: str):

    retriever = get_retriever()

    if retriever is None:
        return "No vector database found."

    docs = retriever.invoke(question)
    context = "\n\n".join(
        doc.page_content
        for doc in docs
    )


    prompt = ChatPromptTemplate.from_template(
        """
        You are a research assistant.

        Context:
        {context}

        Question:
        {question}

        Generate a professional research report.

        Generate a detailed report with:

        1. Introduction
        2. Main Discussion
        3. Key Findings
        4. Conclusion
        
        """
    )

    chain = prompt | llm
    response = chain.invoke(
        {
            "context":context,
            "question":question
        }
    )


    return response.content