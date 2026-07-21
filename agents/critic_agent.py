from agents.state import ResearchState
from service.llm import llm

def critic_agent(state: ResearchState):
    draft = state["draft"]
    prompt = f"""
        You are an expert research reviewer.
        Review the following research draft.
        Draft:

        {draft}

        Evaluate:

        1. Accuracy
        2. Completeness
        3. Structure
        4. Missing Topics
        5. Technical Quality

        Give constructive feedback only.
        Do NOT rewrite the report.
"""

    response = llm.invoke(prompt)
    return {
        "feedback": response.content
    }