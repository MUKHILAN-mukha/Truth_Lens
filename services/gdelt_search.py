"""
gdelt_search.py — Free global news coverage via GDELT Project API.
No API key required. GDELT indexes 100+ countries and dozens of languages.
"""

import requests
from urllib.parse import quote_plus


GDELT_API = "https://api.gdeltproject.org/api/v2/doc/doc"


def search_gdelt(query: str, max_results: int = 5) -> list[dict]:
    """
    Search GDELT for global news coverage of the given query.
    Completely free — no API key needed.

    Returns list of:
        title  : article headline
        source : news outlet
        url    : link
        date   : publication date string
    """
    try:
        response = requests.get(
            GDELT_API,
            params={
                "query": query[:150],
                "mode": "ArtList",
                "maxrecords": max_results,
                "format": "json",
                "sort": "DateDesc",
            },
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        articles = []
        for item in data.get("articles", []):
            articles.append(
                {
                    "title": item.get("title", ""),
                    "source": item.get("domain", ""),
                    "url": item.get("url", ""),
                    "date": item.get("seendate", "")[:8],
                }
            )
        return articles

    except Exception:
        return []


def get_gdelt_coverage_score(articles: list[dict]) -> float:
    """
    Score based on global news coverage volume.
    Many results = claim is widely reported.
    Zero results = either unknown or unreported.
    """
    count = len(articles)
    if count == 0:
        return 30.0
    elif count >= 5:
        return 75.0
    else:
        return 40.0 + (count * 7.0)
