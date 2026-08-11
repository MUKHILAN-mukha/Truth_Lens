import re
import requests


WIKIPEDIA_API_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/"
WIKIPEDIA_SEARCH_URL = "https://en.wikipedia.org/w/api.php"


def search_wikipedia(query: str) -> dict | None:
    """
    Search Wikipedia for the given query and return a summary.
    No API key required.

    Returns:
        title   : Wikipedia page title
        summary : first paragraph summary
        url     : link to Wikipedia page
    """
    try:
        # First do a search to get the right title
        search_resp = requests.get(
            WIKIPEDIA_SEARCH_URL,
            params={
                "action": "opensearch",
                "search": query[:100],
                "limit": 1,
                "namespace": 0,
                "format": "json",
            },
            timeout=8,
        )
        search_resp.raise_for_status()
        search_data = search_resp.json()

        if not search_data[1]:  # No results
            return None

        page_title = search_data[1][0]

        # Get summary of the top result
        summary_resp = requests.get(
            WIKIPEDIA_API_URL + requests.utils.quote(page_title),
            timeout=8,
        )
        summary_resp.raise_for_status()
        summary_data = summary_resp.json()

        if summary_data.get("type") == "disambiguation":
            return None

        return {
            "title": summary_data.get("title", page_title),
            "summary": summary_data.get("extract", "")[:500],
            "url": summary_data.get("content_urls", {})
            .get("desktop", {})
            .get("page", ""),
        }

    except Exception:
        return None


def extract_key_entities(text: str) -> list[str]:
    """
    Simple entity extraction — pull out proper nouns and key phrases
    for Wikipedia lookup without needing spaCy.
    """
    # Extract capitalized multi-word phrases (rough NER)
    pattern = r"\b([A-Z][a-z]+(?: [A-Z][a-z]+)*)\b"
    matches = re.findall(pattern, text)

    # Deduplicate and filter short ones
    entities = list(dict.fromkeys([m for m in matches if len(m) > 3]))
    return entities[:3]  # Top 3 to avoid too many API calls
