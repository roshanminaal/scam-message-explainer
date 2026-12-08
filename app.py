"""SCAMSHIELD AI — Privacy-first Scam Message Classifier & Explainer."""
import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))

from components.header import render_home_hero
from components.result_cards import render_analysis_result
from components.sidebar import render_sidebar
from models.classifier import ScamClassifier
from modules.analyzer import Analyzer
from modules.explanation_generator import get_configured_providers

st.set_page_config(
    page_title="SCAMSHIELD AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS_PATH = Path(__file__).parent / "assets" / "styles.css"
st.markdown(f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

DEMO_SAMPLES = {
    "Campus IT Phishing": "IT Helpdesk: Your university email will be deactivated today. Confirm password at http://bit.ly/uni-reset",
    "Scholarship Fee": "Scholarship Office: Pay ₹499 scholarship processing fee to claim your student grant.",
    "Fake Job Fee": "Work from home job offer. Pay registration fee to receive your offer letter.",
    "Bank KYC Phishing": "Your bank account will be blocked. Update KYC immediately at http://tinyurl.com/abc",
    "Campus Notice (Safe)": "Reminder: Your dentist appointment is tomorrow at 10 AM.",
    "Mixed / Ambiguous": "Hi Roshan, your internship interview is scheduled for Monday. Pay ₹250 portal fee if asked.",
}


@st.cache_resource
def get_analyzer() -> Analyzer:
    return Analyzer()


if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "analyzed_message" not in st.session_state:
    st.session_state.analyzed_message = ""
if "message_input" not in st.session_state:
    st.session_state.message_input = ""
if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Home"


def _clear_analysis() -> None:
    st.session_state.analysis_result = None
    st.session_state.analyzed_message = ""
    st.session_state.message_input = ""


def _load_sample(sample_text: str) -> None:
    st.session_state.message_input = sample_text
    st.session_state.analysis_result = None
    st.session_state.analyzed_message = ""


def _go_to_analyzer() -> None:
    st.session_state.nav_page = "Scam Analyzer"


analyzer = get_analyzer()
page, user_mode = render_sidebar(analyzer.classifier.available)


if page == "Home":
    render_home_hero()
    a, b, c = st.columns(3)
    cards = [
        (a, "Likely Scam", "High-risk signals such as OTP/credential requests, advance fees, or strong ML spam evidence.", "red"),
        (b, "Suspicious", "Mixed signals, shortened URLs, or unverified offers. Pause and verify independently.", "orange"),
        (c, "Safe", "No significant scam indicators detected. Still verify unexpected requests via official channels.", "green"),
    ]
    for col, title, desc, color in cards:
        with col:
            st.markdown(
                f"<div class='metric-card'><div class='dot {color}'></div><h3>{title}</h3><p>{desc}</p></div>",
                unsafe_allow_html=True,
            )

    st.markdown("### Built for two campus workflows")
    u1, u2 = st.columns(2)
    with u1:
        st.markdown(
            "<div class='metric-card'><h3>🎓 For Students</h3>"
            "<p>Check suspicious internship offers, scholarship claims, hostel fee demands, or urgent portal links before paying or sharing OTPs.</p></div>",
            unsafe_allow_html=True,
        )
    with u2:
        st.markdown(
            "<div class='metric-card'><h3>🛟 For Campus Helpdesk</h3>"
            "<p>Triage student-reported SMS, WhatsApp, and email threats faster with priority levels, highlighted evidence, and copy-ready student replies.</p></div>",
            unsafe_allow_html=True,
        )

    st.markdown("### How it works in 3 steps")
    s1, s2, s3 = st.columns(3)
    s1.markdown("**01 — Paste**\nSubmit any suspicious SMS, WhatsApp, email, campus notice, or job offer message.")
    s2.markdown("**02 — Analyze**\nCombines UCI dataset ML classification, contextual scam patterns, and dataset similarity.")
    s3.markdown("**03 — Act & Advise**\nReview highlighted phrases, safety guidance, and helpdesk-ready triage replies.")

    st.button("🚀 Open Scam Analyzer", type="primary", on_click=_go_to_analyzer)
    st.info(
        "Your submitted message is processed temporarily for analysis and is not saved in a persistent "
        "application database. This tool supports awareness and cannot guarantee sender authenticity."
    )

elif page == "Scam Analyzer":
    st.title("Scam Message Analyzer")
    st.caption(f"Active Mode: {user_mode}")
    st.write(
        "Paste a suspicious student or campus message below to classify risk, highlight warning phrases, "
        "and generate guidance or a helpdesk triage reply. Never enter real passwords, OTPs, or banking credentials."
    )

    st.caption("Quick demo samples (click to load):")
    sample_cols = st.columns(len(DEMO_SAMPLES))
    for col, (label_name, sample_text) in zip(sample_cols, DEMO_SAMPLES.items()):
        col.button(label_name, on_click=_load_sample, args=(sample_text,), width="stretch")

    message = st.text_area(
        "Message to analyze",
        key="message_input",
        height=170,
        max_chars=10000,
        placeholder="Paste SMS, WhatsApp, email, loan, or job offer text here…",
    )

    configured = get_configured_providers()
    ai_col1, ai_col2 = st.columns([2, 1])
    with ai_col1:
        use_ai = st.checkbox(
            "Use external AI (Gemini / Groq) to refine the plain-language explanation",
            value=False,
            help="When enabled, the message text is sent to the selected LLM API. Keep unchecked for 100% local analysis.",
        )
    with ai_col2:
        preferred_provider = st.selectbox(
            "AI Provider",
            options=configured if configured else ["Local fallback only"],
            disabled=not (use_ai and configured),
            label_visibility="collapsed",
        )

    if use_ai:
        if configured:
            st.warning(
                f"External AI disclosure: When you click Analyze, the message text (with emails and 10+ digit numbers masked) "
                f"will be transmitted to {preferred_provider} solely to generate a plain-language explanation."
            )
        else:
            st.info("No `GEMINI_API_KEY` or `GROQ_API_KEY` found in environment. Analysis will use the local explainer.")

    btn_analyze, btn_clear = st.columns(2)
    with btn_analyze:
        analyze_clicked = st.button("🔍 Analyze message", type="primary", width="stretch")
    with btn_clear:
        st.button("🧹 Clear analysis", on_click=_clear_analysis, width="stretch")

    if analyze_clicked:
        if not message.strip():
            st.error("Please enter a message first.")
        else:
            with st.spinner("Analyzing ML signals, scam patterns, and similar examples…"):
                try:
                    st.session_state.analysis_result = analyzer.analyze(
                        message,
                        allow_external_ai=use_ai,
                        preferred_ai_provider=preferred_provider if configured else "auto",
                    )
                    st.session_state.analyzed_message = message
                except ValueError as exc:
                    st.error(str(exc))

    if st.session_state.analysis_result:
        render_analysis_result(
            st.session_state.analyzed_message,
            st.session_state.analysis_result,
            user_mode=user_mode,
        )

elif page == "How It Works":
    st.title("How SCAMSHIELD AI Works")
    st.markdown(
        """
        SCAMSHIELD AI uses a **4-layer hybrid architecture** so classification never depends solely on an external LLM:
        1. **Dataset-Based ML Classification:** Text is cleaned and vectorized with TF-IDF (`ngram_range=(1, 2)`) and scored by Logistic Regression trained on the public **UCI SMS Spam Collection**.
        2. **Contextual Pattern Detection:** Inspects 12 scam signal categories (advance fees, OTP/credential requests, job/loan lures, account suspension threats, legal coercion, suspicious URLs, impersonation) while respecting protective context (e.g., *"do not share your OTP"*).
        3. **Similar Example Retrieval:** Uses in-memory TF-IDF cosine similarity to surface the closest labelled reference messages from the UCI dataset without storing user input.
        4. **Generative AI Explanation (Optional):** Uses Gemini or Groq when explicitly enabled by the user to summarize detected warning signs in plain language—without ever overriding the classifier or inventing evidence.
        """
    )

    metrics = ScamClassifier.load_metrics()
    if metrics:
        st.subheader("Model Evaluation Results (Held-Out UCI Test Split)")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Accuracy", f"{metrics['accuracy'] * 100:.2f}%")
        m2.metric("Spam Precision", f"{metrics['precision_spam'] * 100:.2f}%")
        m3.metric("Spam Recall", f"{metrics['recall_spam'] * 100:.2f}%")
        m4.metric("Spam F1-Score", f"{metrics['f1_spam'] * 100:.2f}%")

        c1, c2 = st.columns(2)
        with c1:
            cm = metrics["confusion_matrix"]
            labels = ["Actual Ham", "Actual Spam"]
            pred_labels = ["Pred Ham", "Pred Spam"]
            fig_cm = go.Figure(
                data=go.Heatmap(
                    z=cm,
                    x=pred_labels,
                    y=labels,
                    text=cm,
                    texttemplate="%{text}",
                    colorscale="Blues",
                    showscale=False,
                )
            )
            fig_cm.update_layout(
                title="Confusion Matrix (Held-Out Test Set)",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font={"color": "#0f172a"},
                height=320,
                margin={"l": 20, "r": 20, "t": 50, "b": 20},
            )
            st.plotly_chart(fig_cm, use_container_width=True)

        with c2:
            tv = metrics.get("threshold_validation", {})
            bands = tv.get("held_out_band_distribution", {})
            if bands:
                st.markdown("**Three-Class ML Threshold Validation (Held-Out Test Data)**")
                band_rows = [
                    {
                        "Band": band_name,
                        "Ham Count": counts["ham"],
                        "Spam Count": counts["spam"],
                    }
                    for band_name, counts in bands.items()
                ]
                st.dataframe(pd.DataFrame(band_rows), width="stretch", hide_index=True)
                st.caption(
                    f"Thresholds: Likely Scam ≥ {tv.get('likely_scam_threshold')}, "
                    f"Suspicious ≥ {tv.get('suspicious_threshold')}, Safe < {tv.get('suspicious_threshold')}. "
                    f"Dataset: {metrics.get('dataset_rows_deduplicated')} deduplicated rows "
                    f"({metrics.get('ham_rows')} ham, {metrics.get('spam_rows')} spam)."
                )
    else:
        st.warning("Model metrics not found. Run `python -m models.train_model` to train and evaluate the UCI classifier.")

    st.warning(
        "Dataset Limitation: The UCI SMS Spam Collection is binary (ham/spam) and primarily SMS-based. "
        "The third class (Suspicious) is a transparent, conservative decision layer rather than a direct dataset label."
    )

elif page == "Scam Awareness":
    st.title("Scam Awareness for Students & Campus Helpdesk")
    st.write("Recognize common campus-targeted scams and follow consistent helpdesk triage steps.")

    topics = {
        "🎓 Campus IT & Portal Phishing": (
            "Attackers spoof IT Helpdesk, library, or university email alerts claiming your student portal or email "
            "will be deactivated today unless you verify your password on a shortened link. Always navigate to your "
            "university login page via an official bookmark and report spoofed notices to Campus IT."
        ),
        "🏛️ Fake Scholarship, Hostel & Exam Fee Notices": (
            "Messages impersonating a scholarship office, registrar, or hostel admin demanding an immediate "
            "'processing fee', 'seat confirmation fee', or 'hostel deposit' via UPI or QR code are advance-fee scams. "
            "Verify every fee notice on the official university portal before paying."
        ),
        "💼 Job & Internship Scams": (
            "Scammers impersonate well-known companies or placement cells offering remote work or guaranteed internships, "
            "then demand a 'registration fee', 'laptop deposit', or 'training fee'. Legitimate employers never charge "
            "candidates to receive an offer letter."
        ),
        "🎁 Prize & Lottery Scams": (
            "Messages claiming you won cash, an iPhone, or a lucky draw you never entered—especially when asking "
            "for 'processing charges', 'GST', or clicking a shortened URL—are classic advance-fee frauds."
        ),
        "💳 Instant Loan & OTP / UPI Collect Fraud": (
            "Promises of '100% guaranteed instant loan with zero documents' target students needing quick funds, "
            "while OTP/UPI collect fraud tricks victims into sharing verification codes or approving outgoing payments. "
            "You NEVER need an OTP or UPI PIN to receive money."
        ),
        "🛟 Campus Helpdesk Triage Playbook": (
            "1) Check whether the sender domain and payment channel match official university records. "
            "2) If multiple students report the same lure, escalate to Campus IT Security for a campus-wide alert. "
            "3) If a student already shared credentials or clicked a phishing link, instruct them to reset their campus password immediately."
        ),
    }

    for title, desc in topics.items():
        with st.expander(title, expanded=True if "Campus IT" in title else False):
            st.write(desc)

    st.error("Golden Rule: Never share your OTP, UPI PIN, password, or CVV with anyone—including callers claiming to be bank support or police.")

st.divider()
st.caption(
    "SCAMSHIELD AI  · Your submitted message is processed temporarily for analysis "
    "and is not saved in a persistent application database."
)
