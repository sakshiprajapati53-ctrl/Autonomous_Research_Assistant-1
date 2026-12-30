from typing import Any
from agents.state import ResearchState
from service.llm import invoke_llm

def safe_text(value: Any, limit: int = 500) -> str:
    """Convert source fields to safe, bounded text."""
    if value is None: # handel missing info.
        return ""
    if isinstance(value, (dict, list)):
        value = str(value)
    return str(value)[:limit]

# purpose :- to make different source formats easier to process
def normalize_source(item: Any) -> dict:
    """Support both dictionary and string source records."""
    if isinstance(item, dict):
        return item
    if isinstance(item, str):
        return {"title": item}
    return {"title": str(item)}

def format_authors(authors: Any) -> str:
    if isinstance(authors, list):
        return ", ".join(safe_text(a, 100) for a in authors[:10])
    return safe_text(authors, 300)

def citation_agent(state: ResearchState):
    # It receives the current shared state and returns an update to that state
    topic = safe_text(state.get("topic", ""), 300)
    draft = safe_text(state.get("draft", ""), 10000)
    evidence = safe_text(state.get("evidence", ""), 4000)
    citations = state.get("citations", []) or []
    web_results = state.get("web_results", []) or [] # or [] ensures that if a state value is None, the code uses an empty list
    academic_results = state.get("academic_results", []) or []

    source_blocks = [] #stores formatted source information for the LLM
    source_ids = [] # stores valid IDs that the LLM is allowed to use

    # PDF sources
    for index, citation in enumerate(citations[:10], start=1):
        source_id = f"PDF-{index}"
        source_ids.append(source_id)
        source_blocks.append(
            f"[{source_id}]\n"
            f"Source details: {safe_text(citation, 700)}"
        )

    # Web sources
    for index, raw_item in enumerate(web_results[:10], start=1):
        item = normalize_source(raw_item)
        source_id = f"WEB-{index}"
        source_ids.append(source_id)
        source_blocks.append(
            f"[{source_id}]\n"
            f"Title: {safe_text(item.get('title'), 200)}\n"
            f"URL: {safe_text(item.get('url'), 300)}\n"
            f"Snippet: {safe_text(item.get('snippet'), 700)}"
        )

    # Academic sources
    for index, raw_item in enumerate(academic_results[:10], start=1):
        paper = normalize_source(raw_item)
        source_id = f"ACADEMIC-{index}"
        source_ids.append(source_id)
        source_blocks.append(
            f"[{source_id}]\n"
            f"Title: {safe_text(paper.get('title'), 250)}\n"
            f"Authors: {format_authors(paper.get('authors', []))}\n"
            f"Year: {safe_text(paper.get('year'), 20)}\n"
            f"DOI: {safe_text(paper.get('doi'), 150)}\n"
            f"URL: {safe_text(paper.get('url'), 300)}\n"
            f"Abstract: {safe_text(paper.get('abstract'), 900)}"
        )
# combine all sources
    available_sources = (
        "\n\n".join(source_blocks)
        if source_blocks
        else "No external or PDF source records were provided."
    )

    valid_ids = ", ".join(source_ids) if source_ids else "None"
    prompt = f"""
You are a careful research citation-mapping agent
TOPIC:
{topic}

RESEARCH DRAFT:
{draft}

EXTRACTED EVIDENCE:
{evidence}

AVAILABLE SOURCE RECORDS:
{available_sources}

VALID SOURCE IDS:
{valid_ids}

TASK:
Map important factual claims in the draft to the supplied sources

STRICT RULES:
1. Use only the source records provided in this prompt.
2. Never invent titles, authors, DOIs, URLs, page numbers, or evidence.
3. A source ID is valid only if it appears in VALID SOURCE IDS.
4. Do not assume a source supports a claim from its title alone.
5. Use an abstract or snippet only for claims it actually supports.
6. If the available source text is insufficient, mark the claim
   [UNSUPPORTED] or [NEEDS FULL-TEXT VERIFICATION].
7. Do not claim that a URL, DOI, or publication was independently verified.
8. Do not rewrite the report or create new factual claims.
9. Keep quoted evidence short and faithful to the supplied text.
10. If no sources are supplied, mark factual claims unsupported.

For each important factual claim, return:

CLAIM:
<claim from the draft>

CITATION:
<one valid source ID, or UNSUPPORTED>

EVIDENCE:
<supporting text from the supplied source, or explain why unavailable>

STATUS:
<SUPPORTED BY PROVIDED TEXT / PARTIALLY SUPPORTED / UNSUPPORTED /
NEEDS FULL-TEXT VERIFICATION>

REASON:
<brief explanation>

At the end, return:

UNSUPPORTED CLAIMS:
- <claim, or None>

NEEDS VERIFICATION:
- <source or claim needing external verification, or None>

IMPORTANT:
This is a preliminary mapping based on supplied source text.
Do not describe it as independent source verification.
"""

    response = invoke_llm("citation", prompt) # sends the prompt to your configured citation model
    mapping = safe_text(response.content, 12000)

    print(f"[CITATION] Available source records: {len(source_ids)}")
    print(f"[CITATION] Mapping generated: {bool(mapping.strip())}")

    return {
        "citation_mapping": mapping
    }
