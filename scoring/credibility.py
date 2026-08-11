def calculate_credibility_score(
    fact_check_score: float,
    ai_confidence: float,
    ai_label: str,
    news_score: float,
    clickbait_score: float,
    weights: dict = None,
) -> dict:
    """
    Weighted credibility score formula:
        Fact Check Evidence   : 40% (default)
        AI Classification     : 30% (default)
        News Coverage         : 20% (default)
        Language Analysis     : 10% (default)

    All inputs normalized to 0-100 where 100 = fully credible.
    """

    if weights is None:
        w_fc = 0.40
        w_ai = 0.30
        w_news = 0.20
        w_lang = 0.10
    else:
        w_fc = weights.get("fact_check", 40) / 100.0
        w_ai = weights.get("ai", 30) / 100.0
        w_news = weights.get("news", 20) / 100.0
        w_lang = weights.get("language", 10) / 100.0

    # AI classification score (0-100, credible = high)
    if ai_label == "credible":
        ai_score = ai_confidence
    elif ai_label == "misinformation":
        ai_score = 100 - ai_confidence
    else:  # uncertain
        ai_score = 50

    # Language score: high clickbait = low credibility
    language_score = max(0, 100 - clickbait_score)

    # Weighted formula
    total_w = w_fc + w_ai + w_news + w_lang
    if total_w > 0:
        final_score = (
            (fact_check_score * w_fc)
            + (ai_score * w_ai)
            + (news_score * w_news)
            + (language_score * w_lang)
        ) / total_w
    else:
        final_score = 50.0

    final_score = round(min(max(final_score, 0), 100), 1)

    # Verdict thresholds
    if final_score >= 75:
        verdict = "LIKELY CREDIBLE"
    elif final_score >= 40:
        verdict = "INSUFFICIENT EVIDENCE"
    else:
        verdict = "LIKELY MISINFORMATION"

    return {
        "score": final_score,
        "verdict": verdict,
        "breakdown": {
            "fact_check": round(fact_check_score, 1),
            "ai_classification": round(ai_score, 1),
            "news_coverage": round(news_score, 1),
            "language_analysis": round(language_score, 1),
        },
    }
