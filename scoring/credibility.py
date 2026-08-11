def calculate_credibility_score(
    fact_check_score: float,
    ai_confidence: float,
    ai_label: str,
    news_score: float,
    clickbait_score: float,
) -> dict:
    """
    Weighted credibility score formula:
        Fact Check Evidence   : 40%
        AI Classification     : 30%
        News Coverage         : 20%
        Language Analysis     : 10%

    All inputs normalized to 0-100 where 100 = fully credible.

    Returns:
        score   : 0-100
        verdict : "LIKELY MISINFORMATION" | "INSUFFICIENT EVIDENCE" | "LIKELY CREDIBLE"
        breakdown : dict of component scores
    """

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
    final_score = (
        (fact_check_score * 0.40)
        + (ai_score * 0.30)
        + (news_score * 0.20)
        + (language_score * 0.10)
    )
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
