from agents.state import ResearchState
from service.llm import llm

def writer_agent(state: ResearchState):

    topic = state["topic"]
    draft = state["draft"]
    feedback = state["feedback"]

    prompt = f"""
        You are a professional technical writer.
        Your task is to improve the research draft using the review feedback.
        Research Topic:
        {topic}

        Research Draft:
        {draft}

        Reviewer Feedback:
        {feedback}

        Write a polished research report.
        Requirements:
        - Improve clarity and flow.
        - Fix weaknesses identified in the feedback.
        - Keep all factual information consistent with the provided draft and context.
        - Do not invent unsupported facts.

        Structure the report as:

        # Title
        ## Introduction
        ## Background
        ## Main Discussion
        ## Key Findings
        ## Challenges
        ## Future Scope
        ## Conclusion
        """

    response = llm.invoke(prompt)

    return {
        "final_report": response.content
    }