import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs, unquote

SEARCH_URL = "https://html.duckduckgo.com/html/"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
    )
}
def clean_url(url: str) -> str:
    """Extract the actual destination URL from a search result."""

    parsed = urlparse(url)
    if "duckduckgo.com" in parsed.netloc:
        actual_url = parse_qs(parsed.query).get("uddg", [])

        if actual_url:
            return unquote(actual_url[0])

    return url

def web_search(query: str, limit: int = 5):
    """Search the web and return structured search results."""

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if limit < 1:
        raise ValueError("Search limit must be at least 1.")

    params = {
        "q": query.strip(),
    }

    try:
        response = requests.get(
            SEARCH_URL,
            params=params,
            headers=HEADERS,
            timeout=15
        )

        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        results = []

        for item in soup.select(".result"):
            title_element = item.select_one(".result__title a")
            snippet_element = item.select_one(".result__snippet")

            if not title_element:
                continue

            title = title_element.get_text(" ", strip=True)
            url = clean_url(title_element.get("href", ""))
            snippet = (
                snippet_element.get_text(" ", strip=True)
                if snippet_element else ""
            )

            if not title or not url.startswith(("http://", "https://")):
                continue

            results.append({
                "title": title,
                "url": url,
                "snippet": snippet
            })

            if len(results) >= limit:
                break

        print(f"[WEB SEARCH] Results found: {len(results)}")

        return results

    except requests.RequestException as e:
        print(f"[WEB SEARCH ERROR] {e}")
        return []

    except Exception as e:
        print(f"[WEB SEARCH PARSING ERROR] {e}")
        return []
