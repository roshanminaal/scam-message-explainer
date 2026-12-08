import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from modules.analyzer import Analyzer
from modules.explanation_generator import _minimize_for_external_llm
from modules.phrase_highlighter import highlighted_html


@pytest.fixture(scope="module")
def analyzer():
    return Analyzer()


@pytest.mark.parametrize(
    "case_name,message,expected",
    [
        (
            "Obvious prize scam",
            "Congratulations! You won ₹50,000. Pay ₹499 processing charges to claim your prize.",
            "Likely Scam",
        ),
        (
            "Normal appointment reminder",
            "Reminder: Your dentist appointment is tomorrow at 10 AM.",
            "Safe",
        ),
        (
            "Fake job offer requiring registration fees",
            "Work from home job offer. Pay registration fee to receive your offer letter.",
            "Likely Scam",
        ),
        (
            "Suspicious loan approval message",
            "Instant guaranteed loan approval, apply today.",
            "Suspicious",
        ),
        (
            "Fake bank KYC update",
            "Your bank account will be blocked. Update KYC immediately at http://tinyurl.com/abc",
            "Likely Scam",
        ),
        (
            "OTP-sharing request",
            "Share your OTP with our support executive to verify your account.",
            "Likely Scam",
        ),
        (
            "Normal college announcement",
            "College notice: Internal exams begin Monday. Check the timetable on the student portal.",
            "Safe",
        ),
        (
            "Suspicious shortened URL",
            "Your parcel is waiting. Track it here https://bit.ly/track-now",
            "Suspicious",
        ),
        (
            "Numbers and symbols only",
            "1234567890 !!! ###",
            "Safe",
        ),
        (
            "Ambiguous mixed legitimate and suspicious language",
            "Hi Roshan, your internship interview is scheduled for Monday. Pay ₹250 portal fee if asked.",
            "Suspicious",
        ),
        (
            "Threatening coercion scam",
            "Final notice: Cyber cell will take legal action and issue an arrest warrant unless you pay fine.",
            "Likely Scam",
        ),
        (
            "Benign urgent academic message (context check)",
            "Urgent: Please submit your lab assignment by 5 PM today.",
            "Safe",
        ),
        (
            "Benign winning announcement (context check)",
            "Congratulations on winning the coding contest! See you at the award ceremony.",
            "Safe",
        ),
        (
            "Campus IT helpdesk phishing",
            "IT Helpdesk: Your university email will be deactivated today. Confirm password at http://bit.ly/uni-reset",
            "Likely Scam",
        ),
        (
            "Fake scholarship processing fee",
            "Scholarship Office: Pay ₹499 scholarship processing fee to claim your student grant.",
            "Likely Scam",
        ),
        (
            "Benign campus IT maintenance notice",
            "IT Helpdesk notice: Scheduled maintenance on the student portal tonight from 11 PM to 12 AM.",
            "Safe",
        ),
    ],
)
def test_classification_cases(analyzer, case_name, message, expected):
    result = analyzer.analyze(message)
    assert result["classification"] == expected, f"Failed case: {case_name}"
    assert 0 <= result["confidence"] <= 100
    assert result["ml_available"] is True
    assert result["reasons"]
    assert result["explanation"]
    assert result["advice"]
    assert result["helpdesk_triage"]["priority"]
    assert result["helpdesk_triage"]["helpdesk_action"]
    assert result["helpdesk_triage"]["student_reply"]


def test_empty_input(analyzer):
    with pytest.raises(ValueError):
        analyzer.analyze("   ")


def test_very_long_message(analyzer):
    with pytest.raises(ValueError):
        analyzer.analyze("a" * 10001)


def test_exact_highlight_only(analyzer):
    msg = "Pay ₹499 processing charges now."
    result = analyzer.analyze(msg)
    html_out = highlighted_html(msg, result["phrases"])
    assert "<mark" in html_out
    assert "<script>" not in highlighted_html("<script>alert(1)</script>", result["phrases"])


def test_highlight_phrases_exist_in_original_message(analyzer):
    samples = [
        "The word free is used in a normal sentence.",
        "Congratulations! You won ₹50,000. Pay ₹499 processing charges to claim your prize.",
        "Your bank account will be blocked. Update KYC immediately at http://tinyurl.com/abc",
    ]
    for msg in samples:
        result = analyzer.analyze(msg)
        for item in result["phrases"]:
            assert item["phrase"].lower() in msg.lower()
            assert item["reason"]
            assert item["technique"]


def test_protective_otp_warning_is_not_flagged_as_otp_request(analyzer):
    result = analyzer.analyze("Your loan application is under review. Do not share your OTP with anyone.")
    assert all(item["key"] != "otp_request" for item in result["phrases"])


def test_external_ai_fallback_without_keys(analyzer, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    result = analyzer.analyze(
        "Congratulations! You won ₹50,000. Pay ₹499 processing charges to claim your prize.",
        allow_external_ai=True,
    )
    assert result["classification"] == "Likely Scam"
    assert result["ai_provider_used"] == "Local rule-based explainer"


def test_external_llm_data_minimization():
    raw = "Contact user@example.com or call 987654321012 to verify."
    minimized = _minimize_for_external_llm(raw)
    assert "user@example.com" not in minimized
    assert "987654321012" not in minimized
    assert "[REDACTED_EMAIL]" in minimized
    assert "[REDACTED_NUMBER]" in minimized
