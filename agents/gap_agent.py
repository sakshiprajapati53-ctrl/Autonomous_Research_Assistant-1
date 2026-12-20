from typing import Dict, Any
from agents.state import ResearchState
from service.llm import invoke_llm
import re

def gap_agent(state: ResearchState) -> Dict[str, Any]:
    topic = state.get("topic", "")
    draft = state.get("draft", "")
    evidence = state.get("evidence", "")
    feedback = state.get("feedback", "")
    source_evaluation = state.get("source_evaluation","")
    current_iteration = state.get("iteration", 0)

    prompt = f"""
You are a Research Gap Detection Agent.

Your job is to identify missing information that
must be researched before the final report can be
considered sufficiently complete.

Research Topic:
{topic}

Research Draft
{draft}

Extracted Eveidence
{evidence}

Critic Feedback
{feedback}

Source Evaluation
{source_evaluation}

Identify:

1. Important topics missing from the research.
2. Claims that have insufficient evidence.
3. Research areas that require stronger sources.
4. Questions that remain unanswered.
5. Contradictions that need investigation.
6. Important aspects of the topic that have not
   been adequately researched.

Rules:

- Do NOT invent facts.
- Do NOT answer the missing questions yourself.
- Only identify what needs additional research.
- Do not create unnecessary gaps.
- Focus only on gaps that can improve the final report.

Return EXACTLY this format:
RESEARCH_COMPLETE: YES or NO
RESEARCH_GAPS:

- <specific research gap>
- <specific research gap>
- <specific research gap>

FOLLOW_UP_QUERIES:

- <search query for gap 1>
- <search query for gap 2>
- <search query for gap 3>

REASON:

<short explanation of why additional research
is or is not required>
"""
    response = invoke_llm("gap",prompt)
    result = str(response.content or "").strip()

    # Parse the completion decision robustly.
    match = re.search(
        r"RESEARCH_COMPLETE\s*:\s*(YES|NO)\b",
        result,
        re.IGNORECASE,
    )

    # If the response format is invalid, request more research.
    research_complete = (
        match.group(1).upper() == "YES"
        if match
        else False
    )

    needs_more_research = not research_complete

    # Extract research gaps.
    research_gaps = []

    if "RESEARCH_GAPS:" in result:
        section = result.split("RESEARCH_GAPS:", 1)[1]

        if "FOLLOW_UP_QUERIES:" in section:
            section = section.split("FOLLOW_UP_QUERIES:", 1)[0]

        for line in section.splitlines():
            line = line.strip()

            if line.startswith("-"):
                value = line[1:].strip()

                if value and value.lower() != "none":
                    research_gaps.append(value)

    # Extract follow-up queries.
    follow_up_queries = []

    if "FOLLOW_UP_QUERIES:" in result:
        section = result.split("FOLLOW_UP_QUERIES:", 1)[1]

        if "REASON:" in section:
            section = section.split("REASON:", 1)[0]

        for line in section.splitlines():
            line = line.strip()

            if line.startswith("-"):
                value = line[1:].strip()

                if value and value.lower() != "none":
                    follow_up_queries.append(value)

    # Count additional research rounds only when research is needed.
    next_iteration = (
        current_iteration + 1
        if needs_more_research
        else current_iteration
    )

    print(f"[GAP] Complete: {research_complete}")
    print(f"[GAP] Iteration: {current_iteration} -> {next_iteration}")
    print(f"[GAP] Gaps found: {len(research_gaps)}")

    return {
        "research_gaps": research_gaps,
        "search_queries": follow_up_queries,
        "needs_more_research": needs_more_research,
        "gap_analysis": result,
        "iteration": next_iteration,
    }
