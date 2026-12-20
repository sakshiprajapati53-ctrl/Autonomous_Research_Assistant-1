from agents.state import ResearchState
from service.llm import invoke_llm

def clip_text(value, limit=500):
    """Safely convert values to text and limit prompt size."""
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        value = str(value)
    return str(value)[:limit]

def normalize_item(item):
    """Accept both dictionary and string research results."""
    if isinstance(item, dict):
        return item
    if isinstance(item, str):
        return {"title": item}
    return {"title": str(item)}

def format_web_results(results):
    lines = []

    for raw_item in (results or [])[:3]:
        item = normalize_item(raw_item)

        lines.append(
            f"Title: {clip_text(item.get('title'), 100)}\n"
            f"URL: {clip_text(item.get('url'), 150)}\n"
            f"Snippet: {clip_text(item.get('snippet'), 250)}"
        )

    return "\n\n".join(lines)

def format_academic_results(results):
    lines = []

    for raw_item in (results or [])[:3]:
        item = normalize_item(raw_item)
        authors = item.get("authors", [])

        if isinstance(authors, list):
            authors_text = ", ".join(
                clip_text(author, 80) for author in authors
            )
        else:
            authors_text = clip_text(authors, 200)

        lines.append(
            f"Title: {clip_text(item.get('title'), 120)}\n"
            f"Authors: {authors_text}\n"
            f"Year: {clip_text(item.get('year'), 10)}\n"
            f"DOI: {clip_text(item.get('doi'), 100)}\n"
            f"URL: {clip_text(item.get('url'), 150)}\n"
            f"Abstract: {clip_text(item.get('abstract'), 250)}"
        )

    return "\n\n".join(lines)

def research_agent(state: ResearchState):
    topic = clip_text(state.get("topic"), 300)
    context = clip_text(state.get("context"), 1500)

    research_plan = state.get("research_plan", [])
    research_objectives = state.get("research_objectives", [])

    web_evidence = format_web_results(
        state.get("web_results", [])
    )

    academic_evidence = format_academic_results(
        state.get("academic_results", [])
    )

    evidence = clip_text(state.get("evidence", ""), 1500)
    source_evaluation = clip_text(
        state.get("source_evaluation", ""), 700
    )

    if isinstance(research_plan, str):
        plan_text = research_plan
    else:
        plan_text = "\n".join(
            f"- {clip_text(item, 200)}"
            for item in (research_plan or [])
        )

    if isinstance(research_objectives, str):
        objectives_text = research_objectives
    else:
        objectives_text = "\n".join(
            f"- {clip_text(item, 200)}"
            for item in (research_objectives or [])
        )

    gaps = "\n".join(
        f"- {clip_text(gap, 150)}"
        for gap in (state.get("research_gaps", []) or [])[:3]
    )

    prompt = f"""
You are an expert AI Research Assistant.

Create a research draft using only the evidence provided.
Do not invent facts, statistics, sources, or citations.
Distinguish missing evidence from established findings.

Research Topic:
{topic}

Research Plan:
{plan_text}

Research Objectives:
{objectives_text}

Local PDF / Vector Database Context:
{context}

Web Research Evidence:
{web_evidence}

Academic Research Evidence:
{academic_evidence}

Extracted Evidence:
{evidence}

Source Evaluation:
{source_evaluation}

Research Gaps:
{gaps}

Write a structured draft with:
1. Introduction
2. Background
3. Main Discussion
4. Key Findings
5. Limitations
6. Future Scope

Use source-backed claims wherever possible.
Do not treat a paper title alone as evidence for detailed claims.
If evidence is insufficient for a section, state that clearly.
The draft will be reviewed by a critic agent.
"""
    
    response = invoke_llm("research", prompt)
    return {"draft": str(response.content or "")}
