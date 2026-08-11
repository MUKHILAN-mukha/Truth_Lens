import google.generativeai as genai
from config import GEMINI_API_KEY

_model = None


def _get_model():
    global _model
    if _model is None:
        genai.configure(api_key=GEMINI_API_KEY)
        _model = genai.GenerativeModel("gemini-1.5-flash")
    return _model


def extract_main_claim(text: str) -> str:
    """
    Use Gemini to extract the single core factual claim from the input.
    """
    if not GEMINI_API_KEY:
        # Fallback: return first sentence
        sentences = text.split(".")
        return sentences[0].strip() if sentences else text[:200]

    try:
        model = _get_model()
        prompt = f"""Extract the single most important factual claim from the following text.
Return ONLY the claim itself as a short sentence. No explanation, no prefix.
If the text contains no specific factual claim, return the main topic as a statement.

Text:
{text[:1500]}

Claim:"""
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception:
        sentences = text.split(".")
        return sentences[0].strip() if sentences else text[:200]


def classify_content(text: str, claim: str) -> dict:
    """
    Use Gemini to classify whether the content is credible, misinformation, or uncertain.

    Returns:
        label      : "credible" | "misinformation" | "uncertain"
        confidence : 0-100
        reasoning  : short explanation string
    """
    if not GEMINI_API_KEY:
        return {"label": "uncertain", "confidence": 50, "reasoning": "AI classification unavailable."}

    try:
        model = _get_model()
        prompt = f"""You are a fact-checking AI. Analyze the following text and claim.
Classify it as one of: credible, misinformation, or uncertain.

Text: {text[:1000]}
Main Claim: {claim}

Respond in this exact format:
LABEL: [credible/misinformation/uncertain]
CONFIDENCE: [0-100]
REASONING: [one sentence explanation]"""

        response = model.generate_content(prompt)
        raw = response.text.strip()

        label = "uncertain"
        confidence = 50
        reasoning = ""

        for line in raw.split("\n"):
            line = line.strip()
            if line.startswith("LABEL:"):
                val = line.replace("LABEL:", "").strip().lower()
                if val in ("credible", "misinformation", "uncertain"):
                    label = val
            elif line.startswith("CONFIDENCE:"):
                try:
                    confidence = int(line.replace("CONFIDENCE:", "").strip())
                except ValueError:
                    confidence = 50
            elif line.startswith("REASONING:"):
                reasoning = line.replace("REASONING:", "").strip()

        return {"label": label, "confidence": confidence, "reasoning": reasoning}

    except Exception:
        return {"label": "uncertain", "confidence": 50, "reasoning": "Classification failed."}


def generate_explanation(
    text: str,
    claim: str,
    verdict: str,
    score: float,
    fact_checks: list,
    news_articles: list,
    suspicious_keywords: list,
    wiki_result: dict | None,
) -> str:
    """
    Generate a human-readable explanation for the verdict using Gemini.
    """
    if not GEMINI_API_KEY:
        return f"Analysis complete. Credibility score: {score}/100. Verdict: {verdict}."

    # Build evidence context
    fc_summary = ""
    if fact_checks:
        fc_lines = [
            f"- {fc['publisher']}: rated '{fc['rating']}' — {fc['claim_text'][:100]}"
            for fc in fact_checks[:3]
        ]
        fc_summary = "Fact-checks found:\n" + "\n".join(fc_lines)
    else:
        fc_summary = "No direct fact-checks found."

    news_summary = ""
    if news_articles:
        news_lines = [
            f"- {a['source']}: {a['title'][:80]}"
            for a in news_articles[:3]
        ]
        news_summary = "News coverage:\n" + "\n".join(news_lines)
    else:
        news_summary = "No related news coverage found."

    wiki_summary = ""
    if wiki_result:
        wiki_summary = f"Wikipedia context: {wiki_result['title']} — {wiki_result['summary'][:200]}"

    keywords_summary = f"Suspicious language detected: {', '.join(suspicious_keywords)}" if suspicious_keywords else "No highly suspicious language detected."

    try:
        model = _get_model()
        prompt = f"""You are TruthLens AI, a misinformation detection system.
Write a concise, factual explanation for why this content received a credibility score of {score}/100 and verdict: {verdict}.

Claim analyzed: {claim}

Evidence gathered:
{fc_summary}
{news_summary}
{wiki_summary}
{keywords_summary}

Write 3-4 bullet points explaining the verdict. Be specific. Cite the sources above.
Start each bullet with a relevant emoji (✅ for supporting, ❌ for contradicting, ⚠️ for warning, 📰 for news, 📖 for wiki).
Do not say "I" or "we". Be direct and factual."""

        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception:
        return f"Credibility score: {score}/100. Verdict: {verdict}."


def generate_awareness_message(verdict: str) -> str:
    """Return an educational awareness message based on the verdict."""
    messages = {
        "LIKELY MISINFORMATION": (
            "⚠️ Do not share this content. It shows strong indicators of misinformation. "
            "Verify using multiple reliable sources like Reuters, BBC, or official government websites before believing or forwarding."
        ),
        "INSUFFICIENT EVIDENCE": (
            "🔍 No strong evidence was found to confirm or deny this claim. "
            "Treat it with caution. Search for coverage on trusted news outlets and official sources before sharing."
        ),
        "LIKELY CREDIBLE": (
            "✅ This content appears to be credible based on available evidence. "
            "Always cross-check with the original source before sharing."
        ),
    }
    return messages.get(verdict, "Please verify this information using trusted sources before sharing.")
