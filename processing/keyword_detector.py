import re

# ── Phrase-level suspicious patterns ──────────────────────────────────────
SUSPICIOUS_PHRASES = [
    "share before deleted", "share before it's deleted", "share before they delete",
    "they don't want you to know", "they dont want you to know",
    "government is hiding", "mainstream media won't tell",
    "100% proven", "100% guaranteed", "guaranteed cure",
    "miracle cure", "doctors hate", "big pharma hiding",
    "wake up sheeple", "wake up people",
    "breaking news", "shocking truth", "you won't believe",
    "share this immediately", "share now", "forward this",
    "before it gets deleted", "going viral",
    "secret they don't want", "exposed",
    "must watch", "must share", "urgent warning",
    "banned from", "censored",
    "deep state", "new world order",
    "watch before deleted", "watch before removed",
    "free money", "click here to claim",
]

# ── Single-word red flags ──────────────────────────────────────────────────
SUSPICIOUS_WORDS = [
    "shocking", "miracle", "secret", "urgent", "warning",
    "exclusive", "leaked", "banned", "censored", "exposed",
    "unbelievable", "incredible", "bombshell", "explosive",
    "conspiracy", "illuminati", "hoax",
]


def detect_suspicious_language(text: str) -> dict:
    """
    Returns:
        keywords     : list of suspicious terms found
        indicators   : list of structural signals (caps, punctuation, etc.)
        clickbait_score : 0-100
    """
    text_lower = text.lower()
    found_phrases = []
    found_words = []
    indicators = []

    # Phrase detection
    for phrase in SUSPICIOUS_PHRASES:
        if phrase in text_lower:
            found_phrases.append(phrase.title())

    # Word detection
    words_in_text = re.findall(r"\b\w+\b", text_lower)
    for word in SUSPICIOUS_WORDS:
        if word in words_in_text:
            found_words.append(word.upper())

    # Structural signals
    caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
    exclamation_count = text.count("!")
    question_count = text.count("?")
    word_count = len(words_in_text)

    if caps_ratio > 0.35:
        indicators.append(f"Excessive capitalization ({round(caps_ratio*100)}% uppercase)")
    if exclamation_count >= 3:
        indicators.append(f"Excessive exclamation marks ({exclamation_count})")
    if question_count >= 3:
        indicators.append(f"Excessive question marks ({question_count})")
    if word_count < 20 and (exclamation_count >= 2 or caps_ratio > 0.4):
        indicators.append("Very short post with high emotional intensity")
    if not re.search(r"(https?://|www\.)", text) and len(text) > 100:
        indicators.append("No verifiable source or link provided")

    all_keywords = list(set(found_phrases + found_words))

    # Clickbait score
    score = 0
    score += min(len(found_phrases) * 20, 50)
    score += min(len(found_words) * 10, 30)
    score += min(len(indicators) * 10, 20)
    clickbait_score = min(score, 100)

    return {
        "keywords": all_keywords,
        "indicators": indicators,
        "clickbait_score": clickbait_score,
    }
