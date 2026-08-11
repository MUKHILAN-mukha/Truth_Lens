import requests
from config import NEWS_API_KEY, NEWSAPI_URL


def search_news(query: str, max_results: int = 6) -> list[dict]:
    """
    Search NewsAPI for articles related to the claim.
    Includes description field for proof quote extraction.
    """
    if not NEWS_API_KEY:
        return []

    query = query[:100] if len(query) > 100 else query

    try:
        response = requests.get(
            NEWSAPI_URL,
            params={
                "apiKey": NEWS_API_KEY,
                "q": query,
                "language": "en",
                "sortBy": "relevancy",
                "pageSize": max_results,
            },
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        articles = []
        for art in data.get("articles", []):
            if art.get("title") and art.get("title") != "[Removed]":
                articles.append(
                    {
                        "title": art.get("title", ""),
                        "source": art.get("source", {}).get("name", "Unknown"),
                        "description": art.get("description", "") or "",
                        "url": art.get("url", ""),
                        "date": (art.get("publishedAt", "") or "")[:10],
                    }
                )

        return articles

    except Exception:
        return []
