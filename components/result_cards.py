"""Result cards, Plotly visualizations, and phrase highlighting display."""
import html

import plotly.graph_objects as go
import streamlit as st

from modules.phrase_highlighter import highlighted_html

COLOR_MAP = {
    "Likely Scam": ("red", "#ef4444"),
    "Suspicious": ("orange", "#f59e0b"),
    "Safe": ("green", "#22c55e"),
}


def _confidence_gauge(confidence: int, label: str, accent_hex: str) -> go.Figure:
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=confidence,
            number={"suffix": "%", "font": {"size": 34, "color": "#0f172a"}},
            title={"text": f"Confidence in '{label}'", "font": {"size": 14, "color": "#334155"}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#475569"},
                "bar": {"color": accent_hex},
                "bgcolor": "#f0f7ff",
                "borderwidth": 1,
                "bordercolor": "#93c5fd",
                "steps": [
                    {"range": [0, 45], "color": "rgba(191, 219, 254, 0.5)"},
                    {"range": [45, 75], "color": "rgba(147, 197, 253, 0.5)"},
                    {"range": [75, 100], "color": "rgba(96, 165, 250, 0.45)"},
                ],
            },
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#0f172a"},
        height=230,
        margin={"l": 20, "r": 20, "t": 45, "b": 10},
    )
    return fig


def _evidence_chart(result: dict) -> go.Figure | None:
    ml = result.get("ml_scores")
    pattern_weight = result.get("pattern_weight", 0)
    if not ml and pattern_weight == 0:
        return None

    categories = []
    values = []
    colors = []

    if ml:
        categories.extend(["ML Spam Score", "ML Ham Score"])
        values.extend([round(ml["spam_score"] * 100, 1), round(ml["ham_score"] * 100, 1)])
        colors.extend(["#ef4444", "#22c55e"])

    pattern_pct = min(100.0, round((pattern_weight / 8.0) * 100, 1))
    categories.append("Pattern Risk Index")
    values.append(pattern_pct)
    colors.append("#f59e0b")

    fig = go.Figure(
        go.Bar(
            x=values,
            y=categories,
            orientation="h",
            marker={"color": colors},
            text=[f"{v:.1f}%" for v in values],
            textposition="auto",
        )
    )
    fig.update_layout(
        title={"text": "Evidence Signal Breakdown", "font": {"size": 14, "color": "#334155"}},
        xaxis={"range": [0, 105], "title": "Signal Strength (%)", "gridcolor": "#bfdbfe"},
        yaxis={"autorange": "reversed"},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#0f172a"},
        height=230,
        margin={"l": 20, "r": 20, "t": 45, "b": 30},
    )
    return fig


def render_analysis_result(
    analyzed_message: str, result: dict, user_mode: str = "Student (Self-Check)"
) -> None:
    label = result["classification"]
    css_color, accent_hex = COLOR_MAP[label]

    st.markdown(
        f"""
        <div class="result {css_color}">
            <div class="eyebrow">ANALYSIS RESULT</div>
            <h2>{label.upper()}</h2>
            <p><strong>{result['confidence']}%</strong> · {result['confidence_note']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not result["ml_available"]:
        st.warning(
            "Dataset-trained ML model is not installed yet. This result uses transparent scam-pattern "
            "rules; run `python -m models.train_model` to enable ML evidence."
        )

    viz_left, viz_right = st.columns(2)
    with viz_left:
        st.plotly_chart(_confidence_gauge(result["confidence"], label, accent_hex), use_container_width=True)
    with viz_right:
        ev_fig = _evidence_chart(result)
        if ev_fig is not None:
            st.plotly_chart(ev_fig, use_container_width=True)
        else:
            st.info("Non-alphabetic input evaluated via structural rules only.")

    left, right = st.columns(2)
    with left:
        st.subheader("Why this result?")
        for reason in result["reasons"]:
            st.markdown(f"- {reason}")

        st.subheader("Plain-language explanation")
        st.write(result["explanation"])
        st.caption(f"Explanation source: {result.get('ai_provider_used', 'Local rule-based explainer')}")

    with right:
        st.subheader("Suspicious phrase highlights")
        if result["phrases"]:
            st.markdown(
                f"<div class='message-preview'>{highlighted_html(analyzed_message, result['phrases'])}</div>",
                unsafe_allow_html=True,
            )
            st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
            for item in result["phrases"]:
                phrase_safe = html.escape(item["phrase"])
                reason_safe = html.escape(item["reason"])
                tech_safe = html.escape(item["technique"])
                st.markdown(
                    f"""
                    <div class="phrase-item">
                        <div><strong>Phrase:</strong> <code>{phrase_safe}</code></div>
                        <div><strong>Why suspicious:</strong> {reason_safe}</div>
                        <div class="phrase-tech"><strong>Scam technique:</strong> {tech_safe}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.success("No exact suspicious phrases were identified in the message.")

    st.subheader("Recommended safety action")
    st.info(result["advice"])

    triage = result.get("helpdesk_triage")
    if triage:
        if user_mode == "Campus Helpdesk (Triage)":
            st.subheader("Campus Helpdesk Triage & Student Advisory")
            st.warning(f"**Triage Priority:** {triage['priority']}\n\n{triage['helpdesk_action']}")
            st.markdown("**Ready-to-send reply for student ticket (copy below):**")
            st.code(triage["student_reply"], language=None)
        else:
            with st.expander("Campus Helpdesk Triage & Copyable Student Reply"):
                st.markdown(f"**Triage Priority:** {triage['priority']}")
                st.write(triage["helpdesk_action"])
                st.code(triage["student_reply"], language=None)

    if result["similar_examples"]:
        with st.expander("Similar labelled examples from the UCI dataset"):
            for example in result["similar_examples"]:
                st.markdown(f"**{example['label'].upper()}** · similarity `{example['similarity']:.2f}`")
                st.caption(example["message"])

    st.caption(
        "A Safe result is not a guarantee. This classifier is trained primarily on the UCI SMS Spam "
        "Collection and may not represent every modern scam across WhatsApp, email, or social media."
    )
