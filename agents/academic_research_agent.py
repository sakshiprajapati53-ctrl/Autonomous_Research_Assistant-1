from typing import Dict, Any
from agents.state import ResearchState
from service.academic_search import academic_search

def academic_research_agent(state: ResearchState) -> Dict[str, Any]:
    topic = state.get("topic", "")
    search_queries = state.get("search_queries",[])

    if not search_queries:
        search_queries = [topic]
    # Maximum 3 academic queries per iteration
    search_queries = search_queries[:3]

    academic_results = []

    for query in search_queries:
        results = academic_search(query)
        if results:
            academic_results.extend(results)

    existing_results = state.get("academic_results",[])
    all_results = (existing_results+ academic_results)

    # Remove duplicate papers
    unique_results = []
    seen = set()

    for paper in all_results:
        key = (paper.get("doi")or paper.get("url")or paper.get("title"))

        if key in seen:
            continue

        seen.add(key)
        unique_results.append(paper)

    return {
        "academic_results": unique_results
    }