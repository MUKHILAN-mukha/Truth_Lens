"""
analyzer.py — TruthLens main orchestrator.
Connects all proof sources and returns a structured, evidence-rich result.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from processing.text_cleaner import clean_text, get_summary
from processing.keyword_detector import detect_suspicious_language
from services.factcheck import search_fact_checks, get_fact_check_score
from services.news_search import search_news
from services.gdelt_search import search_gdelt, get_gdelt_coverage_score
from services.wiki_check import search_wikipedia, extract_key_entities
from services.source_credibility import check_source_credibility, get_source_quality_score
from services.llm import (
    extract_main_claim,
    classify_content,
    extract_proof_quotes,
    generate_explanation,
    generate_awareness_message,
)
from scoring.credibility import calculate_credibility_score


def analyze_content(raw_text: str, custom_weights: dict = None) -> dict:
    """
    Full TruthLens proof pipeline.

    Input:  raw text (from text box, OCR, or URL extraction)
    Output: structured result with evidence, proof quotes, scores
    """

    # ── 1. Clean ──────────────────────────────────────────────────────────
    text = clean_text(raw_text)
    text_summary = get_summary(text, max_chars=1000)

    # ── 2. Suspicious language ────────────────────────────────────────────
    suspicious = detect_suspicious_language(text)

    # ── 3. Extract claim ──────────────────────────────────────────────────
    claim = extract_main_claim(text_summary)

    # ── 4. AI classification ──────────────────────────────────────────────
    classification = classify_content(text_summary, claim)

    # ── 5. Fact-check databases ───────────────────────────────────────────
    fact_checks = search_fact_checks(claim)
    fact_check_score = get_fact_check_score(fact_checks)

    # ── 6. NewsAPI search ─────────────────────────────────────────────────
    news_articles = search_news(claim, max_results=6)

    # ── 7. GDELT global coverage (free) ───────────────────────────────────
    gdelt_articles = search_gdelt(claim, max_results=5)
    gdelt_score = get_gdelt_coverage_score(gdelt_articles)

    # Merge for coverage score (GDELT + NewsAPI)
    combined_coverage_score = (gdelt_score * 0.5) + (
        min(len(news_articles) * 10, 70) * 0.5
    ) if news_articles else gdelt_score

    # ── 8. Source quality scoring ─────────────────────────────────────────
    source_quality = get_source_quality_score(news_articles)

    # ── 9. Wikipedia entity check ─────────────────────────────────────────
    entities = extract_key_entities(claim)
    wiki_result = None
    if entities:
        wiki_result = search_wikipedia(entities[0])

    # ── 10. Extract proof quotes from news articles ───────────────────────
    # This is the KEY feature — get exact sentences as proof
    proof_quotes = extract_proof_quotes(claim, news_articles + gdelt_articles)

    # ── 11. Credibility score ─────────────────────────────────────────────
    scoring = calculate_credibility_score(
        fact_check_score=fact_check_score,
        source_quality_score=source_quality,
        ai_confidence=classification["confidence"],
        ai_label=classification["label"],
        news_coverage_score=combined_coverage_score,
        clickbait_score=suspicious["clickbait_score"],
        weights=custom_weights,
    )

    # ── 12. Explanation ───────────────────────────────────────────────────
    explanation = generate_explanation(
        text=text_summary,
        claim=claim,
        verdict=scoring["verdict"],
        score=scoring["score"],
        fact_checks=fact_checks,
        proof_quotes=proof_quotes,
        suspicious_keywords=suspicious["keywords"],
        wiki_result=wiki_result,
        source_quality=source_quality,
    )

    # ── 13. Awareness message ─────────────────────────────────────────────
    awareness = generate_awareness_message(scoring["verdict"])

    return {
        "claim": claim,
        "verdict": scoring["verdict"],
        "score": scoring["score"],
        "score_breakdown": scoring["breakdown"],
        "ai_label": classification["label"],
        "ai_confidence": classification["confidence"],
        "ai_reasoning": classification["reasoning"],
        "suspicious_keywords": suspicious["keywords"],
        "suspicious_indicators": suspicious["indicators"],
        "clickbait_score": suspicious["clickbait_score"],
        "fact_checks": fact_checks,
        "news_articles": news_articles,
        "gdelt_articles": gdelt_articles,
        "proof_quotes": proof_quotes,          # ← Exact quote proof from sources
        "wiki_result": wiki_result,
        "source_quality": source_quality,
        "explanation": explanation,
        "awareness": awareness,
    }
