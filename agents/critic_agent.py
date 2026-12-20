from agents.state import ResearchState
from service.llm import invoke_llm

def critic_agent(state: ResearchState):
    draft = state["draft"]
    prompt = f"""
You are an expert research reviewer.
Review the following research draft.

Research Draft:
{draft}

Evaluate:

1. Accuracy
2. Completeness
3. Structure
4. Missing Topics
5. Technical Quality
6. Evidence Coverage

Return EXACTLY:

NEEDS_MORE_RESEARCH: YES or NO

FEEDBACK:
<detailed constructive feedback>

RESEARCH_GAPS:
- <gap 1>
- <gap 2>
- <gap 3>
"""

    response = invoke_llm("critic",prompt)
    feedback = response.content
    needs_more_research = ("NEEDS_MORE_RESEARCH: YES"in feedback)

    research_gaps = []
    if "RESEARCH_GAPS:" in feedback:
        gaps_section = feedback.split("RESEARCH_GAPS:",1)[1]

        for line in gaps_section.splitlines():
            line = line.strip()
            if line.startswith("-"):
                gap = line[1:].strip()
                if gap:
                    research_gaps.append(gap)

    return {
        "feedback": feedback,
        "research_gaps": research_gaps,
        "needs_more_research": needs_more_research,
        "iteration": state.get("iteration", 0) + 1
    }