"""Sidebar navigation, system status, and privacy notice."""
import streamlit as st

from modules.explanation_generator import get_configured_providers


def render_sidebar(ml_available: bool) -> tuple[str, str]:
    with st.sidebar:
        st.markdown("# 🛡️ SCAMSHIELD AI")
        st.caption("For Students & Campus Helpdesk")
        page = st.radio(
            "Navigation",
            ["Home", "Scam Analyzer", "How It Works", "Scam Awareness"],
            key="nav_page",
            label_visibility="collapsed",
        )
        st.divider()
        st.markdown("**Target User Mode**")
        user_mode = st.radio(
            "Role view",
            ["Student (Self-Check)", "Campus Helpdesk (Triage)"],
            key="user_mode",
            label_visibility="collapsed",
            help="Switch between student self-check guidance and campus helpdesk triage & reply templates.",
        )
        st.divider()
        st.markdown("**System status**")
        if ml_available:
            st.success("ML Classifier: UCI SMS Model Active", icon="✅")
        else:
            st.warning("ML Classifier: Pattern Rules Only", icon="⚠️")

        providers = get_configured_providers()
        if providers:
            st.info(f"Optional AI Configured: {', '.join(providers)}", icon="✨")
        else:
            st.caption("Optional AI: Local explainer active (no external API key set).")

        st.divider()
        st.markdown("**Privacy & Session-Only Guarantee**")
        st.caption(
            "Your submitted message is processed temporarily for analysis and is not saved "
            "in a persistent application database."
        )
        st.caption(
            "If you enable external AI explanations, the message text (with long numbers and "
            "emails masked) is transmitted to that LLM provider solely for explanation."
        )
    return page, user_mode
