import requests
from config import GOOGLE_FACTCHECK_API_KEY, FACTCHECK_API_URL


def search_fact_checks(claim: str) -> list[dict]:
    """
    Query Google Fact Check Tools API for matching fact-checks.

    Returns list of:
        publisher   : name of fact-checking org
        claim_text  : the claim they reviewed
        rating      : their verdict (False, True, Misleading, etc.)
        url         : link to full fact-check article
    """
    if not GOOGLE_FACTCHECK_API_KEY:
        return []

    # Trim claim for API query
    query = claim[:200] if len(claim) > 200 else claim

    try:
        response = requests.get(
            FACTCHECK_API_URL,
            params={
                "key": GOOGLE_FACTCHECK_API_KEY,
                "query": query,
                "pageSize": 5,
                "languageCode": "en",
            },
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        results = []
        for item in data.get("claims", []):
            for review in item.get("claimReview", []):
                results.append(
                    {
                        "publisher": review.get("publisher", {}).get("name", "Unknown"),
                        "claim_text": item.get("text", ""),
                        "rating": review.get("textualRating", "Unknown"),
                        "url": review.get("url", ""),
                    }
                )

        return results

    except requests.RequestException:
        return []
    except Exception:
        return []


def get_fact_check_score(fact_checks: list[dict]) -> float:
    """
    Convert fact-check results into a 0-100 credibility sub-score.

    High score = credible ratings found
    Low score  = false/misleading ratings found
    50         = no fact-checks found (neutral)
    """
    if not fact_checks:
        return 50.0  # Neutral — we just don't know

    # Keywords that indicate the claim is FALSE
    false_indicators = [
        "false", "fake", "misinformation", "misleading",
        "wrong", "incorrect", "debunked", "inaccurate",
        "mostly false", "pants on fire",
    ]
    # Keywords that indicate the claim is TRUE
    true_indicators = [
        "true", "correct", "accurate", "verified",
        "mostly true", "confirmed",
    ]

    false_count = 0
    true_count = 0

    for fc in fact_checks:
        rating_lower = fc.get("rating", "").lower()
        if any(ind in rating_lower for ind in false_indicators):
            false_count += 1
        elif any(ind in rating_lower for ind in true_indicators):
            true_count += 1

    total = false_count + true_count
    if total == 0:
        return 50.0  # Related checks found but verdict unclear

    # Score: 0 if all false, 100 if all true
    score = (true_count / total) * 100
    return round(score, 1)
