"""
app.py — TruthLens AI Streamlit Application
Evidence-based misinformation detection with proof quotes.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from analyzer import analyze_content
from processing.ocr import extract_text_from_image
from services.source_credibility import check_source_credibility

try:
    from newspaper import Article
    NEWSPAPER_AVAILABLE = True
except ImportError:
    NEWSPAPER_AVAILABLE = False

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
st.set_page_config(
    page_title="TruthLens AI — Misinformation Detector",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp {
    background: linear-gradient(135deg, #060610 0%, #0d1117 60%, #080815 100%);
    color: #e6edf3;
}
#MainMenu, footer, header { visibility: hidden; }

/* ── Header ── */
.tl-logo {
    font-size: 2.8rem; font-weight: 800;
    background: linear-gradient(90deg, #58a6ff, #a371f7, #f78166);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text; letter-spacing: -1px;
}
.tl-tagline { color: #8b949e; font-size: 0.95rem; margin-top: 0.25rem; }

/* ── Verdict cards ── */
.verdict-red {
    background: linear-gradient(135deg, rgba(248,81,73,0.12), rgba(248,81,73,0.03));
    border: 1px solid rgba(248,81,73,0.35); border-radius: 14px;
    padding: 1.8rem; text-align: center;
}
.verdict-yellow {
    background: linear-gradient(135deg, rgba(210,153,34,0.12), rgba(210,153,34,0.03));
    border: 1px solid rgba(210,153,34,0.35); border-radius: 14px;
    padding: 1.8rem; text-align: center;
}
.verdict-green {
    background: linear-gradient(135deg, rgba(63,185,80,0.12), rgba(63,185,80,0.03));
    border: 1px solid rgba(63,185,80,0.35); border-radius: 14px;
    padding: 1.8rem; text-align: center;
}
.score-num { font-size: 4.5rem; font-weight: 800; line-height: 1; }
.score-red    { color: #f85149; }
.score-yellow { color: #d2a520; }
.score-green  { color: #3fb950; }
.verdict-label { font-size: 1rem; font-weight: 700; letter-spacing: 2px; margin-top: 0.8rem; }

/* ── Section titles ── */
.section-title {
    font-size: 0.7rem; font-weight: 700; letter-spacing: 2.5px;
    color: #58a6ff; text-transform: uppercase; margin-bottom: 0.9rem;
    padding-bottom: 0.4rem;
    border-bottom: 1px solid rgba(88,166,255,0.2);
}

/* ── PROOF QUOTES — core feature ── */
.proof-supports {
    background: rgba(63,185,80,0.07);
    border-left: 3px solid #3fb950;
    border-radius: 0 10px 10px 0;
    padding: 1rem 1.2rem; margin-bottom: 0.7rem;
}
.proof-contradicts {
    background: rgba(248,81,73,0.07);
    border-left: 3px solid #f85149;
    border-radius: 0 10px 10px 0;
    padding: 1rem 1.2rem; margin-bottom: 0.7rem;
}
.proof-related {
    background: rgba(88,166,255,0.06);
    border-left: 3px solid #58a6ff;
    border-radius: 0 10px 10px 0;
    padding: 1rem 1.2rem; margin-bottom: 0.7rem;
}
.proof-relation-badge {
    font-size: 0.65rem; font-weight: 700; letter-spacing: 1.5px;
    text-transform: uppercase; margin-bottom: 0.35rem;
}
.proof-quote {
    font-style: italic; color: #c9d1d9; font-size: 0.9rem;
    line-height: 1.55; margin: 0.35rem 0;
    border-left: 2px solid rgba(255,255,255,0.1);
    padding-left: 0.8rem;
}
.proof-meta {
    font-size: 0.72rem; color: #8b949e; margin-top: 0.4rem;
}
.source-trusted   { color: #3fb950; font-weight: 600; }
.source-unknown   { color: #8b949e; }
.source-unreliable { color: #f85149; font-weight: 600; }

/* ── Fact check cards ── */
.fc-card {
    background: rgba(248,81,73,0.06);
    border: 1px solid rgba(248,81,73,0.2);
    border-radius: 10px; padding: 1rem 1.2rem; margin-bottom: 0.6rem;
}
.fc-card-green {
    background: rgba(63,185,80,0.06);
    border: 1px solid rgba(63,185,80,0.2);
    border-radius: 10px; padding: 1rem 1.2rem; margin-bottom: 0.6rem;
}
.fc-rating-false { color: #f85149; font-weight: 700; font-size: 0.9rem; }
.fc-rating-true  { color: #3fb950; font-weight: 700; font-size: 0.9rem; }
.fc-publisher { font-size: 0.72rem; color: #8b949e; }
.fc-claim { font-size: 0.83rem; color: #c9d1d9; margin-top: 0.3rem; line-height: 1.5; }

/* ── Wiki card ── */
.wiki-card {
    background: rgba(163,113,247,0.07);
    border-left: 3px solid #a371f7;
    border-radius: 0 10px 10px 0;
    padding: 1rem 1.2rem;
}

/* ── Keyword chips ── */
.keyword-chip {
    display: inline-block;
    background: rgba(248,81,73,0.12);
    border: 1px solid rgba(248,81,73,0.35);
    color: #f85149; border-radius: 20px;
    padding: 3px 12px; font-size: 0.75rem; font-weight: 600;
    margin: 3px; letter-spacing: 0.5px;
}

/* ── Awareness box ── */
.awareness-box {
    background: rgba(88,166,255,0.07);
    border: 1px solid rgba(88,166,255,0.2);
    border-radius: 10px; padding: 1.1rem 1.3rem;
    font-size: 0.92rem; color: #c9d1d9; line-height: 1.65;
}

/* ── Claim box ── */
.claim-box {
    background: rgba(22,27,34,0.7);
    border: 1px solid rgba(48,54,61,0.9);
    border-radius: 8px; padding: 1rem 1.2rem;
    font-style: italic; color: #c9d1d9; font-size: 0.95rem; line-height: 1.6;
}

/* ── Analyze button ── */
.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #1a6b2a, #238636);
    color: white; border: none; border-radius: 8px;
    padding: 0.75rem 2rem; font-size: 1rem; font-weight: 700;
    letter-spacing: 1px; transition: all 0.2s;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #238636, #3fb950);
    transform: translateY(-1px);
    box-shadow: 0 4px 20px rgba(46,160,67,0.3);
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(22,27,34,0.5); border-radius: 8px; padding: 4px; gap: 4px;
}
.stTabs [data-baseweb="tab"] { border-radius: 6px; color: #8b949e; font-weight: 500; }
.stTabs [aria-selected="true"] { background: rgba(88,166,255,0.12) !important; color: #58a6ff !important; }

/* ── Score breakdown progress bars ── */
.stProgress > div > div { border-radius: 6px; }

/* ── GDELT badge ── */
.gdelt-badge {
    display: inline-block; background: rgba(163,113,247,0.12);
    border: 1px solid rgba(163,113,247,0.3); color: #a371f7;
    border-radius: 6px; padding: 2px 9px; font-size: 0.7rem; font-weight: 600;
}
</style>
""", unsafe_allow_html=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# HEADER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
st.markdown("""
<div style="text-align:center;padding:2.2rem 0 1.2rem;">
    <div class="tl-logo">🔍 TruthLens AI</div>
    <div class="tl-tagline">
        Evidence-Based Misinformation Detection &nbsp;·&nbsp; Exact Source Proof &nbsp;·&nbsp; Real Citations
    </div>
    <div style="margin-top:0.7rem;display:flex;justify-content:center;gap:10px;flex-wrap:wrap;">
        <span style="font-size:0.7rem;color:#484f58;background:rgba(48,54,61,0.4);padding:3px 10px;border-radius:20px;">Gemini AI</span>
        <span style="font-size:0.7rem;color:#484f58;background:rgba(48,54,61,0.4);padding:3px 10px;border-radius:20px;">NewsAPI</span>
        <span style="font-size:0.7rem;color:#484f58;background:rgba(48,54,61,0.4);padding:3px 10px;border-radius:20px;">GDELT Project</span>
        <span style="font-size:0.7rem;color:#484f58;background:rgba(48,54,61,0.4);padding:3px 10px;border-radius:20px;">Wikipedia</span>
        <span style="font-size:0.7rem;color:#484f58;background:rgba(48,54,61,0.4);padding:3px 10px;border-radius:20px;">Google Fact Check</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# INPUT SECTION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
input_col, _ = st.columns([2, 0.05])
raw_input_text = ""

with input_col:
    tab_text, tab_url, tab_image = st.tabs(["📝  Text / Post", "🔗  URL / Article", "🖼️  Image / Screenshot"])

    with tab_text:
        st.markdown("<br>", unsafe_allow_html=True)
        raw_input_text = st.text_area(
            label="content",
            placeholder="Paste a news article, social media post, WhatsApp forward, or any claim to verify...",
            height=160,
            label_visibility="collapsed",
            key="text_input",
        )

    with tab_url:
        st.markdown("<br>", unsafe_allow_html=True)
        url_input = st.text_input(
            label="url",
            placeholder="https://example.com/news-article",
            label_visibility="collapsed",
            key="url_input",
        )
        if url_input:
            if NEWSPAPER_AVAILABLE:
                with st.spinner("Extracting article..."):
                    try:
                        article = Article(url_input)
                        article.download()
                        article.parse()
                        raw_input_text = f"{article.title}\n\n{article.text}"
                        st.success(f"✅ Extracted: **{article.title[:80]}**")
                        with st.expander("Preview"):
                            st.write(article.text[:600] + "...")
                    except Exception as e:
                        st.error(f"Extraction failed. Paste the text manually.\n\n`{e}`")
            else:
                st.warning("newspaper3k not installed. Paste the article text in the Text tab.")

    with tab_image:
        st.markdown("<br>", unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            label="image",
            type=["png", "jpg", "jpeg", "webp"],
            label_visibility="collapsed",
            key="image_input",
        )
        if uploaded_file:
            col_img, col_ocr = st.columns([1, 1])
            with col_img:
                st.image(uploaded_file, use_container_width=True)
            with col_ocr:
                with st.spinner("Running OCR..."):
                    image_bytes = uploaded_file.read()
                    ocr_result = extract_text_from_image(image_bytes)
                if ocr_result["success"]:
                    st.success("✅ Text extracted")
                    raw_input_text = st.text_area(
                        "Extracted text (edit if needed):",
                        value=ocr_result["text"],
                        height=150,
                        key="ocr_text",
                    )
                else:
                    st.error(f"OCR failed: {ocr_result['error']}")

    st.markdown("<br>", unsafe_allow_html=True)
    analyze_btn = st.button("🔍  ANALYZE", key="analyze_btn", use_container_width=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# HELPERS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def verdict_style(verdict: str):
    if verdict == "LIKELY MISINFORMATION":
        return "verdict-red", "score-red", "🔴"
    elif verdict == "LIKELY CREDIBLE":
        return "verdict-green", "score-green", "🟢"
    return "verdict-yellow", "score-yellow", "🟡"


def render_bar(label: str, value: float, weight: str):
    st.markdown(
        f"<div style='font-size:0.75rem;color:#8b949e;margin-bottom:2px;'>{label} <span style='color:#484f58;font-size:0.65rem;'>({weight})</span></div>",
        unsafe_allow_html=True,
    )
    st.progress(int(value) / 100)
    st.markdown(
        f"<div style='font-size:0.75rem;color:#c9d1d9;text-align:right;margin-top:-10px;margin-bottom:10px;'>{value}/100</div>",
        unsafe_allow_html=True,
    )


def source_label_html(source_name: str, url: str = "") -> str:
    cred = check_source_credibility(source_name, url)
    tier = cred["tier"]
    css = {"trusted": "source-trusted", "unreliable": "source-unreliable"}.get(tier, "source-unknown")
    icon = {"trusted": "✅", "unreliable": "⛔"}.get(tier, "❓")
    return f'<span class="{css}">{icon} {source_name}</span>'


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# RESULTS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
if analyze_btn:
    if not raw_input_text or len(raw_input_text.strip()) < 10:
        st.warning("⚠️ Please provide content to analyze (at least 10 characters).")
    else:
        with st.spinner("🔍 Analyzing... fetching fact-checks, news coverage, GDELT, Wikipedia..."):
            result = analyze_content(raw_input_text)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("---")
        st.markdown("<br>", unsafe_allow_html=True)

        verdict = result["verdict"]
        score   = result["score"]
        card_cls, score_cls, emoji = verdict_style(verdict)

        # ── TOP ROW: Verdict + Score breakdown ────────────────────────────
        col_v, col_b = st.columns([1, 1.5])

        with col_v:
            st.markdown(f"""
            <div class="{card_cls}">
                <div style="font-size:0.65rem;font-weight:700;letter-spacing:2px;color:#8b949e;text-transform:uppercase;">
                    Credibility Score
                </div>
                <div class="score-num {score_cls}">{score}</div>
                <div style="color:#8b949e;font-size:0.82rem;">out of 100</div>
                <div class="verdict-label" style="margin-top:1rem;">{emoji} {verdict}</div>
                <div style="font-size:0.75rem;color:#8b949e;margin-top:0.3rem;">
                    AI Confidence: {result['ai_confidence']}%
                    &nbsp;·&nbsp;
                    Source Quality: {result['source_quality']}/100
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col_b:
            st.markdown('<div class="section-title">Score Breakdown</div>', unsafe_allow_html=True)
            bd = result["score_breakdown"]
            render_bar("🔎 Fact-Check Databases",  bd["fact_check"],       "35%")
            render_bar("📰 Source Quality",         bd["source_quality"],   "25%")
            render_bar("🤖 AI Classification",      bd["ai_classification"],"25%")
            render_bar("🌐 News Coverage (GDELT+)", bd["news_coverage"],    "10%")
            render_bar("🗣️ Language Analysis",      bd["language_analysis"]," 5%")

        st.markdown("<br>", unsafe_allow_html=True)

        # ── EXTRACTED CLAIM ───────────────────────────────────────────────
        st.markdown('<div class="section-title">Extracted Claim</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="claim-box">"{result["claim"]}"</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── AI EXPLANATION ────────────────────────────────────────────────
        st.markdown('<div class="section-title">Analysis & Verdict Reasoning</div>', unsafe_allow_html=True)
        st.markdown(result["explanation"])

        st.markdown("<br>", unsafe_allow_html=True)

        # ── PROOF QUOTES (CORE FEATURE) ───────────────────────────────────
        proof_quotes = result.get("proof_quotes", [])
        if proof_quotes:
            st.markdown('<div class="section-title">Evidence — Exact Source Proof</div>', unsafe_allow_html=True)

            contradicting = [p for p in proof_quotes if p["relation"] == "CONTRADICTS"]
            supporting    = [p for p in proof_quotes if p["relation"] == "SUPPORTS"]
            related       = [p for p in proof_quotes if p["relation"] == "RELATED"]

            for p in contradicting:
                cred_html = source_label_html(p["source"], p["url"])
                st.markdown(f"""
                <div class="proof-contradicts">
                    <div class="proof-relation-badge" style="color:#f85149;">❌ CONTRADICTS THE CLAIM</div>
                    <div class="proof-quote">"{p['quote']}"</div>
                    <div class="proof-meta">
                        {cred_html} &nbsp;·&nbsp; {p['date']}
                        {"&nbsp;<a href='" + p['url'] + "' target='_blank' style='color:#58a6ff;font-size:0.7rem;'>→ Source</a>" if p['url'] else ""}
                    </div>
                    <div style="font-size:0.78rem;color:#8b949e;margin-top:0.3rem;">{p.get('explanation','')}</div>
                </div>
                """, unsafe_allow_html=True)

            for p in supporting:
                cred_html = source_label_html(p["source"], p["url"])
                st.markdown(f"""
                <div class="proof-supports">
                    <div class="proof-relation-badge" style="color:#3fb950;">✅ SUPPORTS THE CLAIM</div>
                    <div class="proof-quote">"{p['quote']}"</div>
                    <div class="proof-meta">
                        {cred_html} &nbsp;·&nbsp; {p['date']}
                        {"&nbsp;<a href='" + p['url'] + "' target='_blank' style='color:#58a6ff;font-size:0.7rem;'>→ Source</a>" if p['url'] else ""}
                    </div>
                    <div style="font-size:0.78rem;color:#8b949e;margin-top:0.3rem;">{p.get('explanation','')}</div>
                </div>
                """, unsafe_allow_html=True)

            for p in related:
                cred_html = source_label_html(p["source"], p["url"])
                st.markdown(f"""
                <div class="proof-related">
                    <div class="proof-relation-badge" style="color:#58a6ff;">📰 RELATED COVERAGE</div>
                    <div class="proof-quote">"{p['quote']}"</div>
                    <div class="proof-meta">
                        {cred_html} &nbsp;·&nbsp; {p['date']}
                        {"&nbsp;<a href='" + p['url'] + "' target='_blank' style='color:#58a6ff;font-size:0.7rem;'>→ Source</a>" if p['url'] else ""}
                    </div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

        # ── FACT CHECKS ───────────────────────────────────────────────────
        col_fc, col_wiki = st.columns([1.2, 1])

        with col_fc:
            st.markdown('<div class="section-title">Fact-Check Databases</div>', unsafe_allow_html=True)
            if result["fact_checks"]:
                for fc in result["fact_checks"][:4]:
                    is_false = any(
                        w in fc["rating"].lower()
                        for w in ["false", "fake", "misleading", "wrong", "incorrect", "debunked"]
                    )
                    card_css = "fc-card" if is_false else "fc-card-green"
                    rating_css = "fc-rating-false" if is_false else "fc-rating-true"
                    st.markdown(f"""
                    <div class="{card_css}">
                        <div class="fc-publisher">📋 {fc['publisher']}</div>
                        <div class="{rating_css}">Verdict: {fc['rating']}</div>
                        <div class="fc-claim">{fc['claim_text'][:140]}...</div>
                        {"<a href='" + fc['url'] + "' target='_blank' style='font-size:0.72rem;color:#58a6ff;'>→ Open fact-check article</a>" if fc.get('url') else ""}
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div style="color:#8b949e;font-size:0.85rem;padding:0.8rem;
                            background:rgba(22,27,34,0.5);border-radius:8px;line-height:1.6;">
                    No matching entries found in fact-check databases
                    (Google Fact Check, Snopes, PolitiFact, Reuters Fact Check, AltNews).
                    <br><br>
                    <span style="color:#6e7681;">This may indicate a very new claim or one not yet investigated by fact-checkers.</span>
                </div>
                """, unsafe_allow_html=True)

        with col_wiki:
            st.markdown('<div class="section-title">Wikipedia Reference</div>', unsafe_allow_html=True)
            if result["wiki_result"]:
                wiki = result["wiki_result"]
                st.markdown(f"""
                <div class="wiki-card">
                    <div style="font-weight:600;color:#a371f7;font-size:0.9rem;">📖 {wiki['title']}</div>
                    <div style="font-size:0.83rem;color:#c9d1d9;margin-top:0.4rem;line-height:1.55;">{wiki['summary']}</div>
                    {"<a href='" + wiki.get('url','') + "' target='_blank' style='font-size:0.72rem;color:#58a6ff;margin-top:0.4rem;display:inline-block;'>→ Full Wikipedia article</a>" if wiki.get('url') else ""}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown('<div style="color:#6e7681;font-size:0.85rem;">No relevant Wikipedia article found.</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── SUSPICIOUS LANGUAGE ───────────────────────────────────────────
        if result["suspicious_keywords"] or result["suspicious_indicators"]:
            st.markdown('<div class="section-title">Suspicious Language Signals</div>', unsafe_allow_html=True)
            if result["suspicious_keywords"]:
                chips = " ".join(
                    f'<span class="keyword-chip">{kw}</span>'
                    for kw in result["suspicious_keywords"]
                )
                st.markdown(chips, unsafe_allow_html=True)
            if result["suspicious_indicators"]:
                st.markdown("<br>", unsafe_allow_html=True)
                for ind in result["suspicious_indicators"]:
                    st.markdown(f"<div style='font-size:0.85rem;color:#8b949e;margin:3px 0;'>⚠️ {ind}</div>", unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)

        # ── NEWS SOURCES ──────────────────────────────────────────────────
        all_articles = result.get("news_articles", []) + result.get("gdelt_articles", [])
        if all_articles:
            with st.expander(f"📰 All News Sources Found ({len(all_articles)} articles)"):
                for art in all_articles[:10]:
                    source = art.get("source", "Unknown")
                    cred = check_source_credibility(source, art.get("url", ""))
                    icon = {"trusted": "✅", "unreliable": "⛔"}.get(cred["tier"], "❓")
                    is_gdelt = "date" in art and "description" not in art
                    badge = '<span class="gdelt-badge">GDELT</span>' if is_gdelt else ""
                    st.markdown(f"""
                    <div style="padding:0.6rem 0;border-bottom:1px solid rgba(48,54,61,0.4);">
                        <div style="font-size:0.72rem;color:#8b949e;">{icon} {source} · {art.get('date','?')} {badge}</div>
                        <div style="font-size:0.85rem;color:#c9d1d9;margin-top:2px;">{art.get('title','')[:100]}</div>
                        {"<a href='" + art.get('url','') + "' target='_blank' style='font-size:0.7rem;color:#58a6ff;'>→ Read</a>" if art.get('url') else ""}
                    </div>
                    """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── AWARENESS ─────────────────────────────────────────────────────
        st.markdown('<div class="section-title">Awareness</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="awareness-box">{result["awareness"]}</div>', unsafe_allow_html=True)

        st.markdown("""
        <div style="text-align:center;color:#30363d;font-size:0.7rem;margin-top:2rem;padding-bottom:1rem;">
            TruthLens AI &nbsp;·&nbsp; Evidence-based analysis &nbsp;·&nbsp;
            Not a guarantee of absolute truth &nbsp;·&nbsp; Always verify with primary sources
        </div>
        """, unsafe_allow_html=True)
