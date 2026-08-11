"""
source_credibility.py — Local database of known trusted and untrusted sources.
No API key needed. Used to instantly boost/penalize scores based on the outlet.
"""

# ── Tier 1: Globally trusted outlets ──────────────────────────────────────
TRUSTED_OUTLETS = {
    # International wire / broadcast
    "reuters.com": 95, "reuters": 95,
    "bbc.com": 93, "bbc.co.uk": 93, "bbc": 93,
    "apnews.com": 95, "ap news": 95, "associated press": 95,
    "afp.com": 90, "agence france-presse": 90,
    "bloomberg.com": 88, "bloomberg": 88,
    "theguardian.com": 85, "the guardian": 85, "guardian": 85,
    "nytimes.com": 85, "new york times": 85,
    "washingtonpost.com": 83, "washington post": 83,
    "aljazeera.com": 82, "al jazeera": 82,
    "economist.com": 85, "the economist": 85,
    "ft.com": 86, "financial times": 86,
    "time.com": 80, "time magazine": 80,

    # Indian trusted outlets
    "thehindu.com": 88, "the hindu": 88,
    "ndtv.com": 82, "ndtv": 82,
    "theprint.in": 85, "the print": 85,
    "scroll.in": 83, "scroll": 83,
    "thewire.in": 80, "the wire": 80,
    "indiatoday.in": 80, "india today": 80,
    "livemint.com": 82, "mint": 82, "livemint": 82,
    "hindustantimes.com": 78, "hindustan times": 78,
    "economictimes.indiatimes.com": 80, "economic times": 80,
    "pib.gov.in": 92, "press information bureau": 92,

    # Fact-checking organizations
    "snopes.com": 92, "snopes": 92,
    "factcheck.org": 92, "factcheck": 92,
    "politifact.com": 90, "politifact": 90,
    "altnews.in": 90, "altnews": 90,
    "boomlive.in": 88, "boom": 88, "boomlive": 88,
    "factchecker.in": 88,
    "vishvasnews.com": 85, "vishvas news": 85,
    "reuters.com/fact-check": 95,

    # Science / health
    "who.int": 93, "who": 93,
    "cdc.gov": 92, "cdc": 92,
    "nih.gov": 92, "nih": 92,
    "nature.com": 90, "nature": 90,
    "science.org": 90,
    "pubmed.ncbi.nlm.nih.gov": 92, "pubmed": 92,

    # Government
    "gov.in": 88,
    "usa.gov": 88,
    "un.org": 88,
    "europa.eu": 87,
}

# ── Known unreliable / misinformation outlets ──────────────────────────────
UNRELIABLE_OUTLETS = {
    # Known fake news sites
    "beforeitsnews.com", "beforeitsnews",
    "naturalnews.com", "natural news",
    "infowars.com", "infowars",
    "globalresearch.ca", "global research",
    "yournewswire.com",
    "worldnewsdailyreport.com",
    "empirenews.net",
    "newslo.com",
    "satirewire.com",
    "theonion.com",  # Satire — not fake but not real news
    "clickhole.com",
    "nationalreport.net",
    "abcnews.com.co",  # Fake ABC clone
    "cnn.com.de",      # Fake CNN clone
    "usatoday.com.co",
    "thewashingtonpost.com",  # Fake WaPo clone
    "cbsnews.com.co",
    "abcnewsgo.com",
}


def check_source_credibility(source_name: str, url: str = "") -> dict:
    """
    Check if a source is known trusted or known unreliable.

    Returns:
        credibility_score : 0-100 (50 = unknown)
        tier              : "trusted" | "unreliable" | "unknown"
        label             : human-readable label
    """
    source_lower = source_name.lower().strip()
    url_lower = url.lower().strip()

    # Check unreliable first
    for bad in UNRELIABLE_OUTLETS:
        if bad in source_lower or bad in url_lower:
            return {
                "credibility_score": 5,
                "tier": "unreliable",
                "label": f"⛔ Known Unreliable Source",
            }

    # Check trusted
    best_match_score = 0
    for outlet, score in TRUSTED_OUTLETS.items():
        if outlet in source_lower or outlet in url_lower:
            if score > best_match_score:
                best_match_score = score

    if best_match_score > 0:
        return {
            "credibility_score": best_match_score,
            "tier": "trusted",
            "label": f"✅ Trusted Outlet",
        }

    return {
        "credibility_score": 50,
        "tier": "unknown",
        "label": "❓ Unknown Source",
    }


def get_source_quality_score(articles: list[dict]) -> float:
    """
    Aggregate source quality score across all retrieved articles.
    Rewards trusted outlets, penalizes unreliable ones.
    """
    if not articles:
        return 35.0  # No coverage = mild red flag

    total_score = 0
    weights = 0

    for art in articles:
        source = art.get("source", "")
        url = art.get("url", "")
        result = check_source_credibility(source, url)
        total_score += result["credibility_score"]
        weights += 1

    return round(total_score / weights, 1) if weights else 35.0
