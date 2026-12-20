import os
import re
import time
import threading
import requests

OPENALEX_URL = "https://api.openalex.org/works"

REQUEST_DELAY = 1.0
_last_request_time = 0
_request_lock = threading.Lock()

def clean_search_query(query: str, max_words: int = 10) -> str:
    """Convert a research question into a clean academic search query."""
    query = query.replace("\u2011", "-").replace("\u2013", "-")
    query = re.sub(r"[^\w\s-]", " ", query)

    words = query.split()
    return " ".join(words[:max_words])

def extract_abstract(work: dict) -> str:
    """Reconstruct an abstract from OpenAlex inverted index."""

    inverted_index = work.get("abstract_inverted_index")

    if not isinstance(inverted_index, dict):
        return ""

    words = []

    for word, positions in inverted_index.items():
        if not isinstance(positions, list):
            continue

        for position in positions:
            if isinstance(position, int):
                words.append((position, word))

    words.sort(key=lambda item: item[0])

    return " ".join(word for _, word in words)


def academic_search(query: str, limit: int = 5):
    """Retrieve academic research papers from OpenAlex."""

    global _last_request_time

    if not query or not query.strip():
        raise ValueError("Academic search query cannot be empty.")

    if limit < 1:
        raise ValueError("Limit must be at least 1.")

    search_query = clean_search_query(query)

    if not search_query:
        return []

    params = {
        "search": search_query,
        "per-page": min(limit, 25),
    }

    headers = {
        "User-Agent": (
            "AutonomousResearchAssistant/1.0 "
            + os.getenv("OPENALEX_EMAIL", "")
        )
    }

    try:
        # Respect request delay between API calls
        with _request_lock:
            elapsed = time.time() - _last_request_time

            if elapsed < REQUEST_DELAY:
                time.sleep(REQUEST_DELAY - elapsed)

            _last_request_time = time.time()

        response = requests.get(
            OPENALEX_URL,
            params=params,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        data = response.json()
        results = []

        for work in data.get("results", []):

            if not isinstance(work, dict):
                continue

            title = work.get("title")

            if not title:
                continue

            primary_location = work.get("primary_location") or {}
            landing_page = primary_location.get("landing_page_url")

            authors = []

            for authorship in work.get("authorships", []):
                author = authorship.get("author") or {}
                author_name = author.get("display_name")

                if author_name:
                    authors.append(author_name)

            results.append({
                "title": title,
                "url": landing_page or work.get("doi") or work.get("id"),
                "doi": work.get("doi"),
                "year": work.get("publication_year"),
                "authors": authors,
                "abstract": extract_abstract(work),
                "openalex_id": work.get("id"),
                "type": work.get("type"),
                "cited_by_count": work.get("cited_by_count", 0)
            })

        print(f"[ACADEMIC SEARCH] Query: {search_query}")
        print(f"[ACADEMIC SEARCH] Results found: {len(results)}")

        return results

    except requests.exceptions.Timeout:
        print("[ACADEMIC SEARCH ERROR] OpenAlex request timed out.")
        return []

    except requests.exceptions.HTTPError as e:
        print(f"[ACADEMIC SEARCH HTTP ERROR] {e}")
        return []

    except requests.exceptions.RequestException as e:
        print(f"[ACADEMIC SEARCH NETWORK ERROR] {e}")
        return []

    except (ValueError, TypeError, KeyError) as e:
        print(f"[ACADEMIC SEARCH DATA ERROR] {e}")
        return []
