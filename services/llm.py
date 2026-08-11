"""
llm.py — Gemini API integration.
Powers: claim extraction, classification, proof quote extraction, explanation, awareness.
"""

from google import genai
from google.genai import types
from config import GEMINI_API_KEY

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


def _generate(prompt: str) -> str:
    """Single helper to call Gemini and return text."""
    client = _get_client()
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt,
    )
    return response.text.strip()


# ── Claim Extraction ───────────────────────────────────────────────────────
def extract_main_claim(text: str) -> str:
    """Extract the single core factual claim from the input."""
    if not GEMINI_API_KEY:
        sentences = text.split(".")
        return sentences[0].strip() if sentences else text[:200]

    try:
        prompt = f"""Extract the single most important verifiable factual claim from this text.
Return ONLY the claim as a short, clear sentence. No explanation, no prefix.
If there is no specific claim, return the main subject/topic as a factual statement.

Text: {text[:1500]}

Claim:"""
        return _generate(prompt)
    except Exception:
        sentences = text.split(".")
        return sentences[0].strip() if sentences else text[:200]


# ── AI Classification ──────────────────────────────────────────────────────
def classify_content(text: str, claim: str) -> dict:
    """
    Classify whether the content is credible, misinformation, or uncertain.
    Also analyzes the writing style and intent.
    """
    if not GEMINI_API_KEY:
        return {"label": "uncertain", "confidence": 50, "reasoning": "AI classification unavailable."}

    try:
        prompt = f"""You are a professional fact-checker. Analyze this text and claim carefully.

Text: {text[:1200]}
Main Claim: {claim}

Consider:
1. Does the text use manipulative/emotional language?
2. Does it cite sources or present verifiable evidence?
3. Does the claim align with established scientific/factual consensus?
4. Is this from a credible journalistic or official source?

Respond in EXACTLY this format:
LABEL: [credible/misinformation/uncertain]
CONFIDENCE: [0-100]
REASONING: [one precise sentence]"""

        raw = _generate(prompt)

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


# ── Proof Quote Extraction (KEY FEATURE) ──────────────────────────────────
def extract_proof_quotes(claim: str, articles: list[dict]) -> list[dict]:
    """
    For each news article, use Gemini to extract the exact sentence(s) from
    the article's title/description that directly supports or contradicts the claim.

    This is the 'show me the exact line' feature.

    Returns list of:
        source     : outlet name
        url        : article URL
        date       : publication date
        relation   : "SUPPORTS" | "CONTRADICTS" | "RELATED"
        quote      : exact extracted sentence(s) as proof
        explanation: one-line analysis
    """
    if not articles or not GEMINI_API_KEY:
        return []

    # Build compact article list for Gemini
    article_texts = []
    for i, art in enumerate(articles[:6]):
        text = f"[{i+1}] Source: {art.get('source','?')} | Date: {art.get('date','?')}\nHeadline: {art.get('title','')}\nSummary: {art.get('description', art.get('summary', ''))[:300]}"
        article_texts.append(text)

    articles_block = "\n\n".join(article_texts)

    try:
        prompt = f"""You are TruthLens AI analyzing sources for a specific claim.

CLAIM TO VERIFY: "{claim}"

SOURCES FOUND:
{articles_block}

For each source above, analyze if it SUPPORTS, CONTRADICTS, or is RELATED to the claim.
Extract the most relevant sentence or phrase from the source as direct proof.

Respond for each source in EXACTLY this format:
SOURCE[1]: SUPPORTS|CONTRADICTS|RELATED
QUOTE[1]: [The exact key phrase or sentence from the source that serves as proof]
REASON[1]: [One sentence explaining how this source relates to the claim]

SOURCE[2]: ...
QUOTE[2]: ...
REASON[2]: ...

Only include sources that are genuinely relevant. Skip irrelevant ones."""

        raw = _generate(prompt)

        # Parse the structured response
        results = []
        lines = raw.split("\n")

        current = {}
        for line in lines:
            line = line.strip()
            for i, art in enumerate(articles[:6], 1):
                if line.startswith(f"SOURCE[{i}]:"):
                    if current:
                        results.append(current)
                    relation = line.replace(f"SOURCE[{i}]:", "").strip().upper()
                    current = {
                        "source": art.get("source", "Unknown"),
                        "url": art.get("url", ""),
                        "date": art.get("date", ""),
                        "relation": relation if relation in ("SUPPORTS", "CONTRADICTS", "RELATED") else "RELATED",
                        "quote": "",
                        "explanation": "",
                    }
                elif line.startswith(f"QUOTE[{i}]:") and current:
                    current["quote"] = line.replace(f"QUOTE[{i}]:", "").strip()
                elif line.startswith(f"REASON[{i}]:") and current:
                    current["explanation"] = line.replace(f"REASON[{i}]:", "").strip()

        if current and current.get("quote"):
            results.append(current)

        # Filter out empty quotes
        return [r for r in results if r.get("quote")]

    except Exception:
        return []


# ── Main Explanation ───────────────────────────────────────────────────────
def generate_explanation(
    text: str,
    claim: str,
    verdict: str,
    score: float,
    fact_checks: list,
    proof_quotes: list,
    suspicious_keywords: list,
    wiki_result: dict | None,
    source_quality: float,
) -> str:
    """
    Generate a journalist-style explanation for the verdict.
    References specific sources and quotes as proof.
    """
    if not GEMINI_API_KEY:
        return f"Credibility score: {score}/100. Verdict: {verdict}."

    # Build context
    fc_text = ""
    if fact_checks:
        fc_lines = [f"• {fc['publisher']} rated this claim as '{fc['rating']}'" for fc in fact_checks[:3]]
        fc_text = "Fact-check database results:\n" + "\n".join(fc_lines)
    else:
        fc_text = "No matching entries found in fact-check databases (Snopes, PolitiFact, Reuters Fact Check, AltNews)."

    proof_text = ""
    if proof_quotes:
        contradicting = [p for p in proof_quotes if p["relation"] == "CONTRADICTS"]
        supporting = [p for p in proof_quotes if p["relation"] == "SUPPORTS"]
        if contradicting:
            proof_text += f"Contradicting evidence from {len(contradicting)} source(s).\n"
        if supporting:
            proof_text += f"Supporting evidence from {len(supporting)} source(s).\n"

    wiki_text = f"Wikipedia context found: {wiki_result['title']}" if wiki_result else "No Wikipedia context found."
    lang_text = f"Suspicious language detected: {', '.join(suspicious_keywords)}" if suspicious_keywords else "No manipulative language patterns detected."
    quality_text = f"Average source quality of retrieved articles: {source_quality}/100."

    try:
        prompt = f"""You are TruthLens, a professional AI fact-checker. Write a clear, direct analysis explaining this verdict.

CLAIM: "{claim}"
VERDICT: {verdict} (Score: {score}/100)

EVIDENCE GATHERED:
{fc_text}
{proof_text}
{wiki_text}
{lang_text}
{quality_text}

Write 4-5 specific bullet points explaining WHY this verdict was reached.
- Be specific and direct. Reference sources by name.
- Use these emojis: ✅ for credibility signals, ❌ for red flags, ⚠️ for warnings, 📰 for news, 📖 for reference, 🔍 for analysis
- Do NOT use "I" or "we". Do NOT be vague.
- If the source is credible (BBC, Reuters etc.), mention it explicitly as evidence of credibility.
- If misinformation, cite exactly what contradicts the claim."""

        return _generate(prompt)
    except Exception:
        return f"Credibility score: {score}/100. Verdict: {verdict}."


# ── Awareness Message ──────────────────────────────────────────────────────
def generate_awareness_message(verdict: str) -> str:
    messages = {
        "LIKELY MISINFORMATION": (
            "⚠️ **Do not share this content.** Multiple sources indicate this claim is false or misleading. "
            "Cross-check using Reuters, BBC, or official government sources before believing or forwarding."
        ),
        "INSUFFICIENT EVIDENCE": (
            "🔍 **Treat this with caution.** No strong evidence was found to confirm or deny this claim. "
            "Search trusted news outlets and official sources before sharing."
        ),
        "LIKELY CREDIBLE": (
            "✅ **This content appears credible** based on available evidence and source quality. "
            "Always verify by checking the original source directly before sharing."
        ),
    }
    return messages.get(verdict, "Please verify this information using trusted sources before sharing.")
