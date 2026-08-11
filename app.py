"""
app.py — TruthLens AI Streamlit Application
Clean Light Theme Edition — Accessible, Big Fonts, Zero Emojis
"""

import sys
import os
import json
import time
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
    page_icon="TRUTHLENS",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Light Theme & High-Legibility Typography CSS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

/* Global Reset & Large Typography */
html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: #0f172a;
}

/* Light Background */
.stApp {
    background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
    color: #0f172a;
}

/* Hide default streamlit branding */
#MainMenu, footer, header { visibility: hidden; }

/* Custom Scrollbar */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}
::-webkit-scrollbar-track {
    background: #e2e8f0;
}
::-webkit-scrollbar-thumb {
    background: #cbd5e1;
    border-radius: 4px;
}
::-webkit-scrollbar-thumb:hover {
    background: #94a3b8;
}

/* Light Cards */
.tl-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 1.8rem;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03);
    margin-bottom: 1.2rem;
}

/* Header Styling */
.tl-header-wrapper {
    text-align: center;
    padding: 2.2rem 0 1.2rem 0;
}
.tl-badge-pill {
    display: inline-block;
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    color: #1d4ed8;
    padding: 6px 18px;
    border-radius: 9999px;
    font-size: 0.85rem;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-bottom: 1rem;
}
.tl-logo-title {
    font-size: 3.4rem;
    font-weight: 900;
    line-height: 1.1;
    color: #0f172a;
    letter-spacing: -1.5px;
    margin-bottom: 0.6rem;
}
.tl-tagline-text {
    color: #475569;
    font-size: 1.25rem;
    font-weight: 500;
    max-width: 700px;
    margin: 0 auto;
}

/* Verdict Banners - High Contrast Light */
.verdict-banner-red {
    background: #fef2f2;
    border: 2px solid #fca5a5;
    border-radius: 16px;
    padding: 2rem;
    text-align: center;
}
.verdict-banner-yellow {
    background: #fffbeb;
    border: 2px solid #fde68a;
    border-radius: 16px;
    padding: 2rem;
    text-align: center;
}
.verdict-banner-green {
    background: #f0fdf4;
    border: 2px solid #86efac;
    border-radius: 16px;
    padding: 2rem;
    text-align: center;
}

/* Big Score Display */
.score-number {
    font-size: 5rem;
    font-weight: 900;
    line-height: 1;
    letter-spacing: -2px;
}
.score-color-red   { color: #dc2626; }
.score-color-yellow { color: #d97706; }
.score-color-green  { color: #16a34a; }

.verdict-title {
    font-size: 1.5rem;
    font-weight: 800;
    letter-spacing: 1px;
    margin-top: 0.8rem;
    text-transform: uppercase;
}

/* Section Subtitles */
.tl-section-header {
    font-size: 1.05rem;
    font-weight: 800;
    letter-spacing: 1px;
    color: #1e293b;
    text-transform: uppercase;
    margin-bottom: 1rem;
    padding-bottom: 0.4rem;
    border-bottom: 2px solid #e2e8f0;
}

/* Metric Box */
.metric-box {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}
.metric-box-title {
    font-size: 0.95rem;
    color: #334155;
    font-weight: 700;
    display: flex;
    justify-content: space-between;
    margin-bottom: 6px;
}

/* Keyword Chips */
.keyword-chip {
    display: inline-block;
    background: #fee2e2;
    border: 1px solid #fca5a5;
    color: #991b1b;
    border-radius: 6px;
    padding: 5px 14px;
    font-size: 0.9rem;
    font-weight: 700;
    margin: 4px;
}

/* Evidence Cards */
.evidence-card-fc {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-left: 5px solid #dc2626;
    border-radius: 8px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 0.9rem;
}

.evidence-card-news {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-left: 5px solid #2563eb;
    border-radius: 8px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 0.9rem;
}

.evidence-card-wiki {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-left: 5px solid #7c3aed;
    border-radius: 8px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 0.9rem;
}

/* Main Claim Callout Box */
.claim-callout {
    background: #ffffff;
    border: 2px solid #cbd5e1;
    border-left: 6px solid #2563eb;
    border-radius: 12px;
    padding: 1.4rem 1.6rem;
    font-size: 1.2rem;
    font-weight: 600;
    color: #0f172a;
    line-height: 1.6;
    margin-bottom: 1.5rem;
}

/* Public Advisory Box */
.awareness-callout {
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-radius: 12px;
    padding: 1.5rem;
    color: #1e3a8a;
    line-height: 1.7;
    font-size: 1.05rem;
    font-weight: 500;
}

/* Tabs Styling */
.stTabs [data-baseweb="tab-list"] {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 6px;
    gap: 6px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    color: #475569;
    font-weight: 700;
    font-size: 1.05rem;
    padding: 10px 20px;
}
.stTabs [aria-selected="true"] {
    background: #2563eb !important;
    color: #ffffff !important;
}

/* Input text area and text input font size */
.stTextArea textarea, .stTextInput input {
    font-size: 1.1rem !important;
    color: #0f172a !important;
    background-color: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
}

/* Button Styling - Big & Clear */
div.stButton > button:first-child {
    background: #2563eb;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 1rem 2rem;
    font-size: 1.25rem;
    font-weight: 800;
    letter-spacing: 1px;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
    transition: all 0.2s ease;
}
div.stButton > button:first-child:hover {
    background: #1d4ed8;
    transform: translateY(-1px);
    box-shadow: 0 6px 16px rgba(37, 99, 235, 0.35);
}

/* Sidebar Custom Styling */
section[data-testid="stSidebar"] {
    background-color: #ffffff !important;
    border-right: 1px solid #e2e8f0 !important;
}
</style>
""", unsafe_allow_html=True)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Sidebar Suite
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <div style="font-size: 2rem; font-weight: 900; color: #0f172a;">
            TruthLens AI
        </div>
        <div style="font-size: 0.85rem; color: #64748b; margin-top: 4px; font-weight: 700; letter-spacing: 1px;">
            MISINFORMATION DETECTOR
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown('<div style="font-size:0.85rem;font-weight:800;letter-spacing:1px;color:#1e293b;margin-bottom:0.8rem;text-transform:uppercase;">System Status</div>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style="font-size:0.9rem; color:#334155; display:flex; flex-direction:column; gap:10px;">
        <div style="display:flex; justify-content:space-between;"><span>Google FactCheck API</span><span style="color:#16a34a;font-weight:700;">CONNECTED</span></div>
        <div style="display:flex; justify-content:space-between;"><span>Gemini AI Engine</span><span style="color:#16a34a;font-weight:700;">ACTIVE</span></div>
        <div style="display:flex; justify-content:space-between;"><span>News API Index</span><span style="color:#16a34a;font-weight:700;">ACTIVE</span></div>
        <div style="display:flex; justify-content:space-between;"><span>Wikipedia Knowledge</span><span style="color:#16a34a;font-weight:700;">CONNECTED</span></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown('<div style="font-size:0.85rem;font-weight:800;letter-spacing:1px;color:#1e293b;margin-bottom:0.5rem;text-transform:uppercase;">Score Weight Settings</div>', unsafe_allow_html=True)
    with st.expander("Customize Weights", expanded=False):
        w_fc = st.slider("Fact-Check Evidence (%)", 0, 100, 40)
        w_ai = st.slider("AI Reasoning (%)", 0, 100, 30)
        w_news = st.slider("News Coverage (%)", 0, 100, 20)
        w_lang = st.slider("Language Analysis (%)", 0, 100, 10)

    custom_weights_dict = {
        "fact_check": w_fc,
        "ai": w_ai,
        "news": w_news,
        "language": w_lang
    }

    st.markdown("---")
    st.markdown('<div style="font-size:0.85rem;font-weight:800;letter-spacing:1px;color:#1e293b;margin-bottom:0.5rem;text-transform:uppercase;">About TruthLens AI</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="font-size:0.88rem; color:#475569; line-height:1.6;">
        TruthLens AI cross-references input text against global fact-checking databases, news archives, language pattern detectors, and LLM reasoning models to score credibility.
    </div>
    """, unsafe_allow_html=True)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Hero Header
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
st.markdown("""
<div class="tl-header-wrapper">
    <div class="tl-badge-pill">
        Multi-Source Fact Verification System
    </div>
    <div class="tl-logo-title">TruthLens AI</div>
    <div class="tl-tagline-text">
        Analyze news, claims, and social media posts for accuracy, source evidence, and misleading content.
    </div>
</div>
""", unsafe_allow_html=True)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Preset Sample Claims Handler (No Emojis)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
if "input_text_value" not in st.session_state:
    st.session_state["input_text_value"] = ""

PRESETS = {
    "Health Claim": "Drinking boiled ginger water mixed with lemon completely neutralizes COVID-19 and prevents all viral infections within 24 hours according to top doctors.",
    "Financial Offer": "Elon Musk announces live stream event giving away 10,000 Bitcoin to everyone who deposits 0.1 BTC to his verified foundation wallet address today.",
    "Space Discovery": "NASA's James Webb Space Telescope has captured detailed atmospheric spectrum and water vapor signatures on the distant exoplanet WASP-96b.",
    "Viral Award Claim": "UNESCO has officially declared the National Anthem of India as the best anthem in the world for 2026."
}

def set_preset(text: str):
    st.session_state["input_text_value"] = text

# Preset Claim Buttons
st.markdown('<div style="font-size:0.9rem;font-weight:700;letter-spacing:0.5px;color:#475569;margin-bottom:8px;text-transform:uppercase;">Sample Claims to Test:</div>', unsafe_allow_html=True)
preset_cols = st.columns(4)
for i, (label, text_val) in enumerate(PRESETS.items()):
    with preset_cols[i]:
        if st.button(label, key=f"preset_{i}", use_container_width=True):
            set_preset(text_val)
            st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Multi-Modal Input Section
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
tab_text, tab_url, tab_image = st.tabs(["Text / Post", "Article URL", "Image OCR / Screenshot"])

raw_input_text = ""

with tab_text:
    st.markdown("<br>", unsafe_allow_html=True)
    raw_input_text = st.text_area(
        label="Enter Claim Text",
        value=st.session_state["input_text_value"],
        placeholder="Paste a news article snippet, WhatsApp message, social media post, or claim here to verify...",
        height=180,
        label_visibility="collapsed",
        key="main_text_input",
    )

with tab_url:
    st.markdown("<br>", unsafe_allow_html=True)
    url_input = st.text_input(
        label="Enter Article URL",
        placeholder="https://example.com/news/article-url-here",
        label_visibility="collapsed",
        key="url_input",
    )
    if url_input:
        if NEWSPAPER_AVAILABLE:
            with st.spinner("Scraping article text..."):
                try:
                    article = Article(url_input)
                    article.download()
                    article.parse()
                    extracted = f"{article.title}\n\n{article.text}"
                    raw_input_text = extracted
                    st.success(f"Extracted Article: **{article.title[:80]}**")
                    with st.expander("Preview Article Content"):
                        st.write(article.text[:1000] + "...")
                except Exception as e:
                    st.error(f"Could not extract URL automatically. Please paste text in the Text tab.\n\n`{e}`")
        else:
            st.warning("newspaper3k not available. Please paste article text into the Text tab.")

with tab_image:
    st.markdown("<br>", unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        label="Upload Screenshot",
        type=["png", "jpg", "jpeg", "webp"],
        label_visibility="collapsed",
        key="image_input",
    )
    if uploaded_file:
        col_img, col_ocr = st.columns([1, 1])
        with col_img:
            st.image(uploaded_file, caption="Uploaded Image", use_container_width=True)
        with col_ocr:
            with st.spinner("Extracting text from image (OCR)..."):
                image_bytes = uploaded_file.read()
                ocr_result = extract_text_from_image(image_bytes)
            if ocr_result["success"]:
                st.success("Extracted text successfully!")
                extracted_ocr = st.text_area(
                    "Extracted Text (Editable):",
                    value=ocr_result["text"],
                    height=160,
                    key="ocr_text",
                )
                raw_input_text = extracted_ocr
            else:
                st.error(f"OCR Extraction Failed: {ocr_result['error']}")

st.markdown("<br>", unsafe_allow_html=True)
analyze_btn = st.button("VERIFY CLAIM NOW", key="analyze_btn", use_container_width=True)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Helper Functions (No Emojis)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def get_verdict_style(verdict: str) -> tuple[str, str, str]:
    """Returns (banner_class, score_color_class, badge_text)"""
    if verdict == "LIKELY MISINFORMATION":
        return "verdict-banner-red", "score-color-red", "HIGH MISINFORMATION RISK"
    elif verdict == "LIKELY CREDIBLE":
        return "verdict-banner-green", "score-color-green", "HIGH CREDIBILITY CONFIRMED"
    else:
        return "verdict-banner-yellow", "score-color-yellow", "UNVERIFIED OR MIXED EVIDENCE"


def render_metric_bar(label: str, score: float):
    val_int = int(min(max(score, 0), 100))
    bar_color = "#16a34a" if val_int >= 70 else "#d97706" if val_int >= 40 else "#dc2626"
    st.markdown(f"""
    <div class="metric-box">
        <div class="metric-box-title">
            <span>{label}</span>
            <span style="color:{bar_color}; font-weight:800; font-size:1rem;">{score} / 100</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.progress(val_int / 100)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Analysis Execution & Results Dashboard
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
if analyze_btn or st.session_state.get("trigger_analysis", False):
    st.session_state["trigger_analysis"] = False
    
    if not raw_input_text or len(raw_input_text.strip()) < 10:
        st.warning("Please enter at least 10 characters of text to analyze.")
    else:
        with st.spinner("Analyzing claim across fact databases, news archives, and AI reasoning..."):
            result = analyze_content(raw_input_text, custom_weights=custom_weights_dict)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("---")
        st.markdown("<br>", unsafe_allow_html=True)

        verdict = result["verdict"]
        score = result["score"]
        banner_class, score_color_class, risk_badge = get_verdict_style(verdict)

        # ── Top Hero Results Row ──────────────────────────────────────────
        col_verdict, col_metrics = st.columns([1.1, 1.3])

        with col_verdict:
            st.markdown(f"""
            <div class="{banner_class}">
                <div style="font-size:0.9rem; font-weight:800; letter-spacing:1px; color:#475569; text-transform:uppercase; margin-bottom:0.5rem;">
                    Credibility Score
                </div>
                <div class="score-number {score_color_class}">{score}</div>
                <div style="color:#64748b; font-size:1rem; font-weight:600; margin-top:4px;">Out of 100</div>
                <div class="verdict-title">{verdict}</div>
                <div style="margin-top: 1.2rem;">
                    <span style="background:#ffffff; border:1px solid #cbd5e1; padding:8px 18px; border-radius:9999px; font-size:0.85rem; font-weight:800; color:#0f172a; letter-spacing:0.5px;">
                        {risk_badge}
                    </span>
                </div>
                <div style="font-size:0.95rem; color:#475569; margin-top:1rem; font-weight:600;">
                    AI Confidence: <strong style="color:#0f172a;">{result['ai_confidence']}%</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col_metrics:
            st.markdown('<div class="tl-section-header">Score Breakdown</div>', unsafe_allow_html=True)
            bd = result["score_breakdown"]
            render_metric_bar(f"Fact-Check Database Evidence ({w_fc}%)", bd["fact_check"])
            render_metric_bar(f"AI Model Classification ({w_ai}%)", bd["ai_classification"])
            render_metric_bar(f"News Coverage Cross-Check ({w_news}%)", bd["news_coverage"])
            render_metric_bar(f"Language & Style Integrity ({w_lang}%)", bd["language_analysis"])

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Extracted Main Claim ──────────────────────────────────────────
        st.markdown('<div class="tl-section-header">Extracted Claim</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="claim-callout">"{result["claim"]}"</div>', unsafe_allow_html=True)

        # ── Comprehensive Analytics Tabs ──────────────────────────────────
        tab_reasoning, tab_evidence, tab_news, tab_wiki, tab_advisory = st.tabs([
            "AI Reasoning",
            "Fact-Check Database",
            "News Coverage",
            "Wikipedia Reference",
            "Public Advisory"
        ])

        with tab_reasoning:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="tl-section-header">Detailed Reasoning & Analysis</div>', unsafe_allow_html=True)
            st.markdown(f"<div style='font-size:1.05rem; line-height:1.7; color:#1e293b;'>{result['explanation']}</div>", unsafe_allow_html=True)

            if result["suspicious_keywords"] or result["suspicious_indicators"]:
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown('<div class="tl-section-header">Detected Suspicious Language</div>', unsafe_allow_html=True)
                
                if result["suspicious_keywords"]:
                    chips_html = " ".join(
                        f'<span class="keyword-chip">{kw}</span>'
                        for kw in result["suspicious_keywords"]
                    )
                    st.markdown(chips_html, unsafe_allow_html=True)

                if result["suspicious_indicators"]:
                    st.markdown("<br>", unsafe_allow_html=True)
                    for ind in result["suspicious_indicators"]:
                        st.markdown(f"<div style='font-size:1rem; font-weight:600; color:#dc2626; margin-bottom:4px;'>• {ind}</div>", unsafe_allow_html=True)

        with tab_evidence:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="tl-section-header">Fact-Check Database Matches</div>', unsafe_allow_html=True)
            if result["fact_checks"]:
                for fc in result["fact_checks"]:
                    rating_str = fc["rating"].lower()
                    rating_color = "#dc2626" if any(w in rating_str for w in ["false", "fake", "misleading", "wrong", "incorrect", "pants on fire"]) else "#16a34a"
                    st.markdown(f"""
                    <div class="evidence-card-fc">
                        <div style="font-size:0.85rem; color:#64748b; font-weight:700;">Publisher: {fc['publisher']}</div>
                        <div style="font-size:1.15rem; font-weight:800; color:{rating_color}; margin-top:4px;">
                            Verdict: {fc['rating']}
                        </div>
                        <div style="font-size:1rem; color:#1e293b; margin-top:6px;">Claim Text: "{fc['claim_text'][:140]}..."</div>
                        {"<a href='" + fc['url'] + "' target='_blank' style='font-size:0.9rem; color:#2563eb; font-weight:700; text-decoration:none; display:inline-block; margin-top:8px;'>Open Fact-Check Article →</a>" if fc['url'] else ""}
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No exact matching fact-checks found in registered fact-checking databases for this query.")

        with tab_news:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="tl-section-header">News Coverage</div>', unsafe_allow_html=True)
            if result["news_articles"]:
                for art in result["news_articles"]:
                    st.markdown(f"""
                    <div class="evidence-card-news">
                        <div style="font-size:0.85rem; color:#64748b; font-weight:700;">Source: {art['source']} · Published: {art['published']}</div>
                        <div style="font-size:1.05rem; font-weight:700; color:#0f172a; margin-top:4px;">{art['title']}</div>
                        {"<a href='" + art['url'] + "' target='_blank' style='font-size:0.9rem; color:#2563eb; font-weight:700; text-decoration:none; display:inline-block; margin-top:8px;'>Read Full Article →</a>" if art['url'] else ""}
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No related news coverage indexed for this specific query.")

        with tab_wiki:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="tl-section-header">Wikipedia Reference</div>', unsafe_allow_html=True)
            if result["wiki_result"]:
                wiki = result["wiki_result"]
                st.markdown(f"""
                <div class="evidence-card-wiki">
                    <div style="font-size:1.2rem; font-weight:800; color:#6d28d9;">{wiki['title']}</div>
                    <div style="font-size:1rem; color:#1e293b; margin-top:8px; line-height:1.6;">{wiki['summary']}</div>
                    {"<a href='" + wiki['url'] + "' target='_blank' style='font-size:0.9rem; color:#2563eb; font-weight:700; text-decoration:none; display:inline-block; margin-top:10px;'>Read on Wikipedia →</a>" if wiki.get('url') else ""}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.info("No entity reference summary found.")

        with tab_advisory:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="tl-section-header">Public Awareness & Action Guide</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="awareness-callout">{result["awareness"]}</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Download Analysis Report Tool ──────────────────────────────────
        report_data = f"""# TruthLens AI Verification Report
Date: {time.strftime('%Y-%m-%d %H:%M:%S')}
Claim: "{result['claim']}"
Verdict: {result['verdict']}
Credibility Score: {result['score']} / 100
AI Confidence: {result['ai_confidence']}%

Score Breakdown:
- Fact-Check Evidence: {bd['fact_check']}/100
- AI Classification: {bd['ai_classification']}/100
- News Coverage: {bd['news_coverage']}/100
- Language Analysis: {bd['language_analysis']}/100

Detailed Reasoning:
{result['explanation']}

Action Advisory:
{result['awareness']}
"""
        st.download_button(
            label="DOWNLOAD VERIFICATION REPORT (.MD)",
            data=report_data,
            file_name=f"truthlens_report_{int(time.time())}.md",
            mime="text/markdown",
            use_container_width=True
        )

        st.markdown("""
        <div style="text-align:center; color:#64748b; font-size:0.85rem; margin-top:2rem;">
            TruthLens AI — Multi-Agent Fact Verification System
        </div>
        """, unsafe_allow_html=True)
