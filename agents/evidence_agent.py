from typing import Dict, Any
from agents.state import ResearchState
from service.llm import invoke_llm

def evidence_agent(state: ResearchState) -> Dict[str, Any]:
    topic = state.get("topic", "")
    context = state.get("context", "")
    web_results = state.get("web_results", [])
    academic_results = state.get("academic_results", [])

    # Web Evidence

    web_evidence = ""
    for index, result in enumerate(web_results, start=1):

        web_evidence += f"""
        Web Source [{index}]
        Title: {result.get("title", "")}
        URL: {result.get("url", "")}
        Snippet: {result.get("snippet", "")}

        """

    # Academic Evidence

    academic_evidence = ""

    for index, paper in enumerate(
        academic_results,
        start=1
    ):

        authors = ", ".join(
            paper.get("authors", [])
        )

        academic_evidence += f"""
        Academic Source [{index}]
        Title: {paper.get("title", "")}
        Authors: {authors}
        Year: {paper.get("year", "")}
        DOI: {paper.get("doi", "")}
        URL: {paper.get("url", "")}
        Abstract: {paper.get("abstract", "")}

        """

    # Evidence Extraction Prompt

    prompt = f"""
You are an Evidence Extraction Agent in an
autonomous research system.

Research Topic:
{topic}
PDF Evidence:
{context}
WEB Evidence:
{web_evidence}

Academic Evidence:
{academic_evidence}

Your task is to identify the most relevant evidence
for the research topic.

Rules:

1. Use ONLY the provided evidence.
2. Do NOT invent facts.
3. Do NOT add outside knowledge.
4. Ignore irrelevant information.
5. Separate factual claims from vague statements.
6. Preserve source information.
7. Prefer evidence that directly supports theresearch topic.
8. Identify contradictory information if present.
9. Identify evidence that may be useful for:
   - Background
   - Main discussion
   - Applications
   - Benefits
   - Limitations
   - Challenges
   - Future scope

Return the result in this structure:
KEY EVIDENCE:

- Claim:
  <claim>
  Source:
  <source>

  Evidence:
  <supporting evidence>

RELEVANT WEB SOURCES:
- <source>
RELEVANT ACADEMIC SOURCES:
- <source>

POTENTIAL CONTRADICTIONS:
- <contradiction>

INSUFFICIENT EVIDENCE:

- <topic where evidence is insufficient>
"""
    response = invoke_llm("evidence",prompt)

    return {
        "evidence": response.content
    }