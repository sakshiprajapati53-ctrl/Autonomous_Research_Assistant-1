from typing import Dict, Any
from agents.state import ResearchState
from service.llm import invoke_llm

def source_evaluator(state: ResearchState) -> Dict[str, Any]:

    topic = state.get("topic", "")
    evidence = state.get("evidence", "")
    web_results = state.get("web_results", [])
    academic_results = state.get("academic_results", [])
    citations = state.get("citations", [])

    # Web Sources

    web_sources = ""

    for index, result in enumerate(web_results, start=1):

        web_sources += f"""
Web Source [{index}]
Title: {result.get("title", "")}
URL: {result.get("url", "")}
Snippet: {result.get("snippet", "")}
"""

    # Academic Sources

    academic_sources = ""

    for index, paper in enumerate(
        academic_results,
        start=1
    ):

        academic_sources += f"""
Academic Source [{index}]
Title: {paper.get("title", "")}
Authors: {", ".join(paper.get("authors", []))}
Year: {paper.get("year", "")}
DOI: {paper.get("doi", "")}
URL: {paper.get("url", "")}
"""

    # Local PDF Sources

    pdf_sources = "\n".join(
        f"[{index + 1}] {citation}"
        for index, citation in enumerate(citations)
    )

    # Evaluation Prompt

    prompt = f"""
You are a Source Evaluation Agent in an
autonomous research system.

Research Topic:
{topic}

EXTRACTED EVIDENCE
{evidence}

PDF SOURCES
{pdf_sources}

WEB SOURCES 
{web_sources}

ACADEMIC SOURCES
{academic_sources}


Evaluate the available sources.

For each important source evaluate:

1. Relevance
   Does the source directly relate to the topic?

2. Authority
   Is the source from a credible organization,
   publication, academic source, or document?

3. Recency
   Is the source sufficiently recent for the topic?

4. Evidence Quality
   Does the source provide useful evidence rather
   than unsupported statements?

5. Reliability
   Can the information reasonably be trusted?

Do NOT invent information about a source.

If metadata is unavailable, say:
"Insufficient metadata."


Return EXACTLY this structure:

SOURCE EVALUATIONS:

SOURCE:
<source name or URL>

TYPE:
<PDF / WEB / ACADEMIC>

RELEVANCE:
HIGH / MEDIUM / LOW

AUTHORITY:
HIGH / MEDIUM / LOW / UNKNOWN

RECENCY:
HIGH / MEDIUM / LOW / UNKNOWN

EVIDENCE_QUALITY:
HIGH / MEDIUM / LOW

RELIABILITY:
HIGH / MEDIUM / LOW / UNKNOWN

REASON:
<short explanation>

Repeat for important sources.

OVERALL SOURCE QUALITY:

<summary>

WEAK SOURCES:

- <source>

STRONG SOURCES:

- <source>

SOURCE GAPS:

- <missing source type or information>
"""
    response = invoke_llm("source_evaluator",prompt)

    return {"source_evaluation": response.content  }