import requests
from config import NEWS_API_KEY, NEWSAPI_URL


def search_news(query: str, max_results: int = 5) -> list[dict]:
    """
    Search NewsAPI for articles related to the claim.

    Returns list of:
        title       : article headline
        source      : news outlet name
        description : short summary
        url         : link to full article
        published   : date string
    """
    if not NEWS_API_KEY:
        return []

    # Trim query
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
                        "description": art.get("description", ""),
                        "url": art.get("url", ""),
                        "published": art.get("publishedAt", "")[:10],
                    }
                )

        return articles

    except requests.RequestException:
        return []
    except Exception:
        return []


def get_news_coverage_score(articles: list[dict]) -> float:
    """
    Score based on how much credible news coverage exists.

    Many results from major outlets = claim exists in public discourse.
    Zero results = either very new claim OR a claim too obscure/fake to be covered.
    """
    if not articles:
        return 30.0  # Absence of coverage is a mild red flag

    # Trusted outlets list
    trusted_outlets = [
        "reuters", "bbc", "associated press", "ap news",
        "the hindu", "ndtv", "times of india", "india today",
        "bloomberg", "washington post", "new york times",
        "guardian", "al jazeera", "cnn", "abc news", "nbc news",
        "the wire", "scroll", "the print", "livemint",
    ]

    trusted_count = 0
    for article in articles:
        source_lower = article.get("source", "").lower()
        if any(outlet in source_lower for outlet in trusted_outlets):
            trusted_count += 1

    total = len(articles)
    if total == 0:
        return 30.0

    trusted_ratio = trusted_count / total
    # Base 40 + up to 60 based on trusted outlet coverage
    score = 40 + (trusted_ratio * 60)
    return round(min(score, 100), 1)
