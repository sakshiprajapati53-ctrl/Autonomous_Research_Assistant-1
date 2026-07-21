from agents.state import ResearchState
from service.llm import llm

def research_agent(state: ResearchState):

    topic = state["topic"]
    context = state["context"]

    prompt = f"""
        You are an expert AI Research Assistant.
        Use ONLY the provided context.

        Context:
        {context}

        Research Topic:
        {topic}

        Generate a detailed research draft.
        The draft should include:

        1. Introduction
        2. Background
        3. Main Discussion
        4. Key Findings
        5. Future Scope

        Do not invent facts that are not present in the context.
        """

    response = llm.invoke(prompt)
    return {
        "draft": response.content
    }