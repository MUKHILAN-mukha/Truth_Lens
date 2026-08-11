"""
app.py — TruthLens AI Streamlit Application
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from analyzer import analyze_content
from processing.ocr import extract_text_from_image

# ── Try article extraction (URL mode) ─────────────────────────────────────
try:
    from newspaper import Article
    NEWSPAPER_AVAILABLE = True
except ImportError:
    NEWSPAPER_AVAILABLE = False

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Page config
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
st.set_page_config(
    page_title="TruthLens AI — Misinformation Detector",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CSS Styling
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Background */
.stApp {
    background: linear-gradient(135deg, #0a0a0f 0%, #0d1117 50%, #0a0a1a 100%);
    color: #e6edf3;
}

/* Hide streamlit branding */
#MainMenu, footer, header { visibility: hidden; }

/* Header */
.tl-header {
    text-align: center;
    padding: 2.5rem 0 1.5rem;
}
.tl-logo {
    font-size: 3rem;
    font-weight: 800;
    background: linear-gradient(90deg, #58a6ff, #a371f7, #f78166);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -1px;
}
.tl-tagline {
    color: #8b949e;
    font-size: 1rem;
    margin-top: 0.3rem;
    font-weight: 400;
}

/* Cards */
.tl-card {
    background: rgba(22, 27, 34, 0.8);
    border: 1px solid rgba(48, 54, 61, 0.8);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    backdrop-filter: blur(10px);
}

/* Verdict banner */
.verdict-red {
    background: linear-gradient(135deg, rgba(248,81,73,0.15), rgba(248,81,73,0.05));
    border: 1px solid rgba(248,81,73,0.4);
    border-radius: 12px;
    padding: 1.5rem;
    text-align: center;
}
.verdict-yellow {
    background: linear-gradient(135deg, rgba(210,153,34,0.15), rgba(210,153,34,0.05));
    border: 1px solid rgba(210,153,34,0.4);
    border-radius: 12px;
    padding: 1.5rem;
    text-align: center;
}
.verdict-green {
    background: linear-gradient(135deg, rgba(63,185,80,0.15), rgba(63,185,80,0.05));
    border: 1px solid rgba(63,185,80,0.4);
    border-radius: 12px;
    padding: 1.5rem;
    text-align: center;
}

/* Score number */
.score-num {
    font-size: 4rem;
    font-weight: 800;
    line-height: 1;
}
.score-red   { color: #f85149; }
.score-yellow { color: #d2a520; }
.score-green  { color: #3fb950; }

.verdict-label {
    font-size: 1.1rem;
    font-weight: 700;
    letter-spacing: 2px;
    margin-top: 0.5rem;
}

/* Keyword chips */
.keyword-chip {
    display: inline-block;
    background: rgba(248,81,73,0.15);
    border: 1px solid rgba(248,81,73,0.4);
    color: #f85149;
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.78rem;
    font-weight: 600;
    margin: 3px;
    letter-spacing: 0.5px;
}

/* Section title */
.section-title {
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 2px;
    color: #8b949e;
    text-transform: uppercase;
    margin-bottom: 0.8rem;
    padding-bottom: 0.4rem;
    border-bottom: 1px solid rgba(48,54,61,0.6);
}

/* Fact check item */
.fc-item {
    background: rgba(248,81,73,0.08);
    border-left: 3px solid #f85149;
    border-radius: 0 8px 8px 0;
    padding: 0.8rem 1rem;
    margin-bottom: 0.6rem;
}
.fc-publisher { font-size: 0.75rem; color: #8b949e; }
.fc-rating { font-weight: 700; color: #f85149; }
.fc-claim { font-size: 0.85rem; color: #c9d1d9; margin-top: 0.2rem; }

/* News item */
.news-item {
    background: rgba(88,166,255,0.06);
    border-left: 3px solid #58a6ff;
    border-radius: 0 8px 8px 0;
    padding: 0.8rem 1rem;
    margin-bottom: 0.6rem;
}
.news-source { font-size: 0.75rem; color: #8b949e; }
.news-title { font-size: 0.87rem; color: #c9d1d9; margin-top: 0.2rem; }

/* Wiki item */
.wiki-item {
    background: rgba(163,113,247,0.08);
    border-left: 3px solid #a371f7;
    border-radius: 0 8px 8px 0;
    padding: 0.8rem 1rem;
    margin-bottom: 0.6rem;
}

/* Awareness box */
.awareness-box {
    background: rgba(88,166,255,0.08);
    border: 1px solid rgba(88,166,255,0.25);
    border-radius: 10px;
    padding: 1.1rem 1.3rem;
    font-size: 0.92rem;
    color: #c9d1d9;
    line-height: 1.6;
}

/* Progress bars */
.stProgress > div > div { border-radius: 8px; }

/* Claim box */
.claim-box {
    background: rgba(22,27,34,0.6);
    border: 1px solid rgba(48,54,61,0.8);
    border-radius: 8px;
    padding: 0.9rem 1.1rem;
    font-style: italic;
    color: #c9d1d9;
    font-size: 0.95rem;
    line-height: 1.6;
}

/* Analyze button */
.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #238636, #2ea043);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 0.7rem 2rem;
    font-size: 1rem;
    font-weight: 700;
    letter-spacing: 1px;
    transition: all 0.2s;
    cursor: pointer;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #2ea043, #3fb950);
    transform: translateY(-1px);
    box-shadow: 0 4px 15px rgba(46,160,67,0.35);
}

/* Tab styling */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(22,27,34,0.6);
    border-radius: 8px;
    padding: 4px;
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 6px;
    color: #8b949e;
    font-weight: 500;
}
.stTabs [aria-selected="true"] {
    background: rgba(88,166,255,0.15) !important;
    color: #58a6ff !important;
}
</style>
""", unsafe_allow_html=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Header
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
st.markdown("""
<div class="tl-header">
    <div class="tl-logo">🔍 TruthLens AI</div>
    <div class="tl-tagline">AI-Powered Misinformation Detection · Evidence-Based Proof · Real Sources</div>
</div>
""", unsafe_allow_html=True)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Input Section
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
input_col, _ = st.columns([2, 0.05])

with input_col:
    tab_text, tab_url, tab_image = st.tabs(["📝  Text / Post", "🔗  URL / Article", "🖼️  Image / Screenshot"])

    raw_input_text = ""

    with tab_text:
        st.markdown("<br>", unsafe_allow_html=True)
        raw_input_text = st.text_area(
            label="Paste content",
            placeholder="Paste a news article, social media post, WhatsApp forward, or any claim you want to verify...",
            height=160,
            label_visibility="collapsed",
            key="text_input",
        )

    with tab_url:
        st.markdown("<br>", unsafe_allow_html=True)
        url_input = st.text_input(
            label="Enter URL",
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
                        extracted = f"{article.title}\n\n{article.text}"
                        raw_input_text = extracted
                        st.success(f"✅ Extracted: **{article.title[:80]}**")
                        with st.expander("Preview extracted text"):
                            st.write(article.text[:800] + "...")
                    except Exception as e:
                        st.error(f"Could not extract article. Paste the text manually instead.\n\n`{e}`")
            else:
                st.warning("newspaper3k not installed. Please paste the article text in the Text tab.")

    with tab_image:
        st.markdown("<br>", unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            label="Upload image",
            type=["png", "jpg", "jpeg", "webp"],
            label_visibility="collapsed",
            key="image_input",
        )
        if uploaded_file:
            col_img, col_ocr = st.columns([1, 1])
            with col_img:
                st.image(uploaded_file, caption="Uploaded image", use_container_width=True)
            with col_ocr:
                with st.spinner("Extracting text from image (OCR)..."):
                    image_bytes = uploaded_file.read()
                    ocr_result = extract_text_from_image(image_bytes)
                if ocr_result["success"]:
                    st.success("✅ Text extracted successfully")
                    extracted_ocr = st.text_area(
                        "Extracted Text (edit if needed):",
                        value=ocr_result["text"],
                        height=150,
                        key="ocr_text",
                    )
                    raw_input_text = extracted_ocr
                else:
                    st.error(f"OCR failed: {ocr_result['error']}")

    st.markdown("<br>", unsafe_allow_html=True)
    analyze_btn = st.button("🔍  ANALYZE", key="analyze_btn", use_container_width=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Helper functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def get_verdict_style(verdict: str) -> tuple[str, str, str]:
    """Returns (css_class, score_class, emoji)"""
    if verdict == "LIKELY MISINFORMATION":
        return "verdict-red", "score-red", "🔴"
    elif verdict == "LIKELY CREDIBLE":
        return "verdict-green", "score-green", "🟢"
    else:
        return "verdict-yellow", "score-yellow", "🟡"


def render_score_bar(label: str, value: float, color: str = "#58a6ff"):
    st.markdown(f"<div style='font-size:0.78rem;color:#8b949e;margin-bottom:2px;'>{label}</div>", unsafe_allow_html=True)
    st.progress(int(value) / 100)
    st.markdown(f"<div style='font-size:0.8rem;color:#c9d1d9;text-align:right;margin-top:-8px;margin-bottom:10px;'>{value}/100</div>", unsafe_allow_html=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Analysis & Results
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
if analyze_btn:
    if not raw_input_text or len(raw_input_text.strip()) < 10:
        st.warning("⚠️ Please provide content to analyze (minimum 10 characters).")
    else:
        with st.spinner("🔍 Analyzing... Checking fact databases, news sources, and AI classification..."):
            result = analyze_content(raw_input_text)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("---")
        st.markdown("<br>", unsafe_allow_html=True)

        # ── Top result row ────────────────────────────────────────────────
        col_verdict, col_breakdown = st.columns([1, 1.4])

        verdict = result["verdict"]
        score = result["score"]
        card_class, score_class, emoji = get_verdict_style(verdict)

        with col_verdict:
            st.markdown(f"""
            <div class="{card_class}">
                <div style="font-size:0.7rem;font-weight:700;letter-spacing:2px;color:#8b949e;text-transform:uppercase;margin-bottom:0.5rem;">Credibility Score</div>
                <div class="score-num {score_class}">{score}</div>
                <div style="color:#8b949e;font-size:0.85rem;">out of 100</div>
                <div class="verdict-label" style="margin-top:1rem;">{emoji} {verdict}</div>
                <div style="font-size:0.78rem;color:#8b949e;margin-top:0.3rem;">
                    AI Confidence: {result['ai_confidence']}%
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col_breakdown:
            st.markdown('<div class="section-title">Score Breakdown</div>', unsafe_allow_html=True)
            bd = result["score_breakdown"]
            render_score_bar("🔎 Fact-Check Evidence (40%)", bd["fact_check"])
            render_score_bar("🤖 AI Classification (30%)", bd["ai_classification"])
            render_score_bar("📰 News Coverage (20%)", bd["news_coverage"])
            render_score_bar("🗣️ Language Analysis (10%)", bd["language_analysis"])

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Main claim ────────────────────────────────────────────────────
        st.markdown('<div class="section-title">Extracted Claim</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="claim-box">"{result["claim"]}"</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Explanation ───────────────────────────────────────────────────
        st.markdown('<div class="section-title">Why This Verdict?</div>', unsafe_allow_html=True)
        with st.container():
            st.markdown(result["explanation"])

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Suspicious keywords ───────────────────────────────────────────
        if result["suspicious_keywords"] or result["suspicious_indicators"]:
            st.markdown('<div class="section-title">Suspicious Language Detected</div>', unsafe_allow_html=True)

            if result["suspicious_keywords"]:
                chips_html = " ".join(
                    f'<span class="keyword-chip">{kw}</span>'
                    for kw in result["suspicious_keywords"]
                )
                st.markdown(chips_html, unsafe_allow_html=True)

            if result["suspicious_indicators"]:
                st.markdown("<br>", unsafe_allow_html=True)
                for ind in result["suspicious_indicators"]:
                    st.markdown(f"⚠️ {ind}")

            st.markdown("<br>", unsafe_allow_html=True)

        # ── Evidence columns ──────────────────────────────────────────────
        col_fc, col_news = st.columns(2)

        with col_fc:
            st.markdown('<div class="section-title">Fact-Check Results</div>', unsafe_allow_html=True)
            if result["fact_checks"]:
                for fc in result["fact_checks"][:4]:
                    rating_color = "#f85149" if any(
                        w in fc["rating"].lower()
                        for w in ["false", "fake", "misleading", "wrong", "incorrect"]
                    ) else "#3fb950"
                    st.markdown(f"""
                    <div class="fc-item">
                        <div class="fc-publisher">📋 {fc['publisher']}</div>
                        <div class="fc-rating" style="color:{rating_color};">
                            Verdict: {fc['rating']}
                        </div>
                        <div class="fc-claim">{fc['claim_text'][:120]}...</div>
                        {"<a href='" + fc['url'] + "' target='_blank' style='font-size:0.75rem;color:#58a6ff;'>→ Open fact-check</a>" if fc['url'] else ""}
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.markdown('<div class="tl-card" style="color:#8b949e;font-size:0.88rem;">No direct fact-checks found for this claim in major fact-checking databases.</div>', unsafe_allow_html=True)

        with col_news:
            st.markdown('<div class="section-title">News Coverage</div>', unsafe_allow_html=True)
            if result["news_articles"]:
                for art in result["news_articles"][:4]:
                    st.markdown(f"""
                    <div class="news-item">
                        <div class="news-source">📰 {art['source']} · {art['published']}</div>
                        <div class="news-title">{art['title'][:100]}</div>
                        {"<a href='" + art['url'] + "' target='_blank' style='font-size:0.75rem;color:#58a6ff;'>→ Read article</a>" if art['url'] else ""}
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.markdown('<div class="tl-card" style="color:#8b949e;font-size:0.88rem;">No related news coverage found. This may indicate a very new or unverified claim.</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Wikipedia reference ───────────────────────────────────────────
        if result["wiki_result"]:
            wiki = result["wiki_result"]
            st.markdown('<div class="section-title">Wikipedia Reference</div>', unsafe_allow_html=True)
            st.markdown(f"""
            <div class="wiki-item">
                <div style="font-weight:600;color:#a371f7;">📖 {wiki['title']}</div>
                <div style="font-size:0.85rem;color:#c9d1d9;margin-top:0.3rem;">{wiki['summary']}</div>
                {"<a href='" + wiki['url'] + "' target='_blank' style='font-size:0.75rem;color:#58a6ff;'>→ Read on Wikipedia</a>" if wiki.get('url') else ""}
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)

        # ── Awareness message ─────────────────────────────────────────────
        st.markdown('<div class="section-title">Awareness</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="awareness-box">{result["awareness"]}</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div style="text-align:center;color:#484f58;font-size:0.75rem;margin-top:1rem;">
            TruthLens AI · Evidence-based misinformation detection · Not a guarantee of absolute truth or falsity
        </div>
        """, unsafe_allow_html=True)
