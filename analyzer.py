"""
analyzer.py — Main TruthLens orchestrator
Connects all modules and returns a structured result dict.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from processing.text_cleaner import clean_text, get_summary
from processing.keyword_detector import detect_suspicious_language
from services.factcheck import search_fact_checks, get_fact_check_score
from services.news_search import search_news, get_news_coverage_score
from services.wiki_check import search_wikipedia, extract_key_entities
from services.llm import (
    extract_main_claim,
    classify_content,
    generate_explanation,
    generate_awareness_message,
)
from scoring.credibility import calculate_credibility_score


def analyze_content(raw_text: str) -> dict:
    """
    Full TruthLens analysis pipeline.

    Input:  raw text (from text box, OCR, or URL extraction)
    Output: structured result dict
    """

    # ── Step 1: Clean text ────────────────────────────────────────────────
    text = clean_text(raw_text)
    text_summary = get_summary(text, max_chars=1000)

    # ── Step 2: Suspicious language detection ─────────────────────────────
    suspicious = detect_suspicious_language(text)

    # ── Step 3: Extract main claim ────────────────────────────────────────
    claim = extract_main_claim(text_summary)

    # ── Step 4: AI classification ─────────────────────────────────────────
    classification = classify_content(text_summary, claim)

    # ── Step 5: Fact-check lookup ─────────────────────────────────────────
    fact_checks = search_fact_checks(claim)
    fact_check_score = get_fact_check_score(fact_checks)

    # ── Step 6: News coverage search ──────────────────────────────────────
    news_articles = search_news(claim, max_results=5)
    news_score = get_news_coverage_score(news_articles)

    # ── Step 7: Wikipedia entity check ───────────────────────────────────
    entities = extract_key_entities(claim)
    wiki_result = None
    if entities:
        wiki_result = search_wikipedia(entities[0])

    # ── Step 8: Credibility score ─────────────────────────────────────────
    scoring = calculate_credibility_score(
        fact_check_score=fact_check_score,
        ai_confidence=classification["confidence"],
        ai_label=classification["label"],
        news_score=news_score,
        clickbait_score=suspicious["clickbait_score"],
    )

    # ── Step 9: Generate explanation ──────────────────────────────────────
    explanation = generate_explanation(
        text=text_summary,
        claim=claim,
        verdict=scoring["verdict"],
        score=scoring["score"],
        fact_checks=fact_checks,
        news_articles=news_articles,
        suspicious_keywords=suspicious["keywords"],
        wiki_result=wiki_result,
    )

    # ── Step 10: Awareness message ────────────────────────────────────────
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
        "wiki_result": wiki_result,
        "explanation": explanation,
        "awareness": awareness,
    }
