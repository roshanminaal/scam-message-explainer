"""Header and hero section component."""
import streamlit as st


def render_home_hero() -> None:
    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">BUILT FOR STUDENTS &amp; CAMPUS HELPDESK TEAMS</div>
            <h1>Don't Just Detect Scams.<br/><span>Understand Them.</span></h1>
            <p>
                SCAMSHIELD AI helps students spot suspicious internship offers, scholarship fees,
                campus IT phishing, and fake payment links—and helps campus helpdesk teams triage
                reported messages with clear, shareable explanations without saving user data.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
