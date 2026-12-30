from typing import Dict, Any
from agents.state import ResearchState
from service.web_search import web_search

def web_research_agent(state: ResearchState) -> Dict[str, Any]:
    topic = state.get("topic", "")
    search_queries = state.get("search_queries", [])

    if not search_queries and topic:
        search_queries = [topic]

    web_results = []

    for query in search_queries:
        results = web_search(query)

        if results:
            web_results.extend(results)

    existing_results = state.get("web_results",[])
    all_results = existing_results + web_results

    unique_results = []
    seen = set()

    for result in all_results:
        key = result.get("url") or result.get("title")

        if not key:
            continue
        
        key = key.strip().lower()

        if key in seen:
            continue

        seen.add(key)
        unique_results.append(result)
        return {"web_results": unique_results }