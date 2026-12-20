from agents.state import ResearchState
from service.llm import invoke_llm

def safe_text(value, limit=700):
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        value = str(value)
    return str(value)[:limit]

def normalize_source(item):
    if isinstance(item, dict):
        return item
    if isinstance(item, str):
        return {"title": item}
    return {"title": str(item)}

def writer_agent(state: ResearchState):
    topic = safe_text(state.get("topic", ""), 300)
    draft = safe_text(state.get("draft", ""), 10000)
    feedback = safe_text(state.get("feedback", ""), 2000)
    context = safe_text(state.get("context", ""), 3000)
    evidence = safe_text(state.get("evidence", ""), 4000)
    citation_mapping = safe_text(
        state.get("citation_mapping", ""), 6000
    )

    citations = state.get("citations", []) or []
    web_results = state.get("web_results", []) or []
    academic_results = state.get("academic_results", []) or []

    # Create one consistent reference catalogue.
    source_catalog = []
    source_number = 1

    # PDF sources
    for citation in citations[:10]:
        source_catalog.append(
            f"[{source_number}] PDF SOURCE\n"
            f"Details: {safe_text(citation, 500)}"
        )
        source_number += 1

    # Web sources
    for raw_item in web_results[:10]:
        item = normalize_source(raw_item)

        source_catalog.append(
            f"[{source_number}] WEB SOURCE\n"
            f"Title: {safe_text(item.get('title'), 200)}\n"
            f"URL: {safe_text(item.get('url'), 300)}\n"
            f"Snippet: {safe_text(item.get('snippet'), 500)}"
        )
        source_number += 1

    # Academic sources
    for raw_item in academic_results[:10]:
        paper = normalize_source(raw_item)
        authors = paper.get("authors", [])

        if isinstance(authors, list):
            authors = ", ".join(
                safe_text(author, 100) for author in authors[:10]
            )

        source_catalog.append(
            f"[{source_number}] ACADEMIC SOURCE\n"
            f"Title: {safe_text(paper.get('title'), 250)}\n"
            f"Authors: {safe_text(authors, 300)}\n"
            f"Year: {safe_text(paper.get('year'), 20)}\n"
            f"DOI: {safe_text(paper.get('doi'), 150)}\n"
            f"URL: {safe_text(paper.get('url'), 300)}\n"
            f"Abstract: {safe_text(paper.get('abstract'), 700)}"
        )
        source_number += 1

    available_sources = (
        "\n\n".join(source_catalog)
        if source_catalog
        else "No source records available."
    )
    prompt = f"""You are a professional evidence-based research writer

RESEARCH TOPIC:
{topic}

RESEARCH DRAFT:
{draft}

REVIEWER FEEDBACK:
{feedback}

LOCAL PDF CONTEXT:
{context}

EXTRACTED EVIDENCE:
{evidence}

CITATION MAPPING:
{citation_mapping}

AVAILABLE SOURCE CATALOGUE:
{available_sources}

STRICT RULES:

1. Use only information supported by the supplied evidence.
2. Do not invent facts, statistics, authors, studies or URLs.
3. Use only references from AVAILABLE SOURCE CATALOGUE.
4. Use the same reference number in the report and reference list.
5. Do not cite a source merely because its title is relevant.
6. Prefer claims marked SUPPORTED BY PROVIDED TEXT in citation mapping.
7. Do not use claims marked UNSUPPORTED as established facts.
8. If evidence is insufficient, explicitly mention the limitation.
9. Do not claim that a DOI or source is independently verified.
10. Do not invent missing source metadata.
11. Do not mention internal agents or workflow.
12. Avoid unsupported generalizations and repetitive content.
13. A source about an unrelated topic must not support a claim.
14. Include only sources actually cited in the report.
15. Do not create citations for sources that do not support the claim.

REFERENCE NUMBERING:
The source catalogue already assigns reference numbers.
Preserve those exact numbers. Do not renumber sources.
Do not create a reference that is absent from the catalogue.

REPORT STRUCTURE:

# {topic}

## Introduction
## Background
## Main Discussion
## Key Findings
## Challenges
## Future Scope
## Conclusion
## References

REFERENCE FORMAT:
[1] Available source metadata.
[2] Available source metadata.

Include only cited references.
If no source supports a factual claim, state that evidence is insufficient.
If no source is cited, write:
No verified sources available.

Return only the final research report.
"""

    response = invoke_llm("writer", prompt)

    final_report = str(response.content or "").strip()

    if not final_report:
        raise ValueError("Writer agent returned an empty report.")

    print(f"[WRITER] Report generated: {len(final_report)} characters")
    print(f"[WRITER] Available references: {len(source_catalog)}")

    return {"final_report": final_report}
