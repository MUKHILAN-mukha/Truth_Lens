"""
credibility.py — Weighted credibility scoring engine.

Score formula:
    Fact-Check Evidence       35%   (direct fact-check database results)
    Source Quality            25%   (credibility of news outlets covering the story)
    AI Classification         25%   (Gemini semantic analysis)
    News Coverage Volume      10%   (how widely reported this is)
    Language Analysis          5%   (suspicious/manipulative language signals)
"""


def calculate_credibility_score(
    fact_check_score: float,
    source_quality_score: float,
    ai_confidence: float,
    ai_label: str,
    news_coverage_score: float,
    clickbait_score: float,
) -> dict:
    """
    All inputs are 0-100 where 100 = fully credible.

    Returns:
        score     : 0-100 final credibility score
        verdict   : "LIKELY MISINFORMATION" | "INSUFFICIENT EVIDENCE" | "LIKELY CREDIBLE"
        breakdown : dict of component scores with weights
    """

    # AI classification → convert label+confidence to 0-100 credibility
    if ai_label == "credible":
        ai_score = ai_confidence
    elif ai_label == "misinformation":
        ai_score = 100 - ai_confidence
    else:  # uncertain
        ai_score = 50.0

    # Language: high clickbait = low credibility
    language_score = max(0.0, 100.0 - clickbait_score)

    # Weighted formula
    final_score = (
        (fact_check_score     * 0.35)
        + (source_quality_score * 0.25)
        + (ai_score             * 0.25)
        + (news_coverage_score  * 0.10)
        + (language_score       * 0.05)
    )
    final_score = round(min(max(final_score, 0), 100), 1)

    # Verdict thresholds
    if final_score >= 72:
        verdict = "LIKELY CREDIBLE"
    elif final_score >= 40:
        verdict = "INSUFFICIENT EVIDENCE"
    else:
        verdict = "LIKELY MISINFORMATION"

    return {
        "score": final_score,
        "verdict": verdict,
        "breakdown": {
            "fact_check":      round(fact_check_score, 1),
            "source_quality":  round(source_quality_score, 1),
            "ai_classification": round(ai_score, 1),
            "news_coverage":   round(news_coverage_score, 1),
            "language_analysis": round(language_score, 1),
        },
    }
