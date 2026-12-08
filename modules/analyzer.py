"""Combines dataset-trained ML evidence with contextual pattern signals and optional LLM explanations."""
import csv
import re
from pathlib import Path

from models.classifier import ScamClassifier
from modules.explanation_generator import generate_ai_explanation
from modules.pattern_detector import detect_patterns
from modules.retrieval import ExampleRetriever
from modules.text_cleaner import clean_text

LIKELY_SCAM_ML_THRESHOLD = 0.85
SUSPICIOUS_ML_THRESHOLD = 0.45


class Analyzer:
    def __init__(self):
        self.classifier = ScamClassifier()
        # Read only the static public reference dataset; never store user-submitted messages.
        dataset_path = Path(__file__).resolve().parents[1] / "data" / "SMSSpamCollection"
        examples, labels = [], []
        if dataset_path.exists():
            with dataset_path.open(encoding="utf-8") as handle:
                for row in csv.reader(handle, delimiter="\t"):
                    if len(row) == 2 and row[0] in {"ham", "spam"}:
                        examples.append(row[1])
                        labels.append(row[0])
        self.retriever = ExampleRetriever(examples, labels)

    def analyze(
        self,
        message: str,
        allow_external_ai: bool = False,
        preferred_ai_provider: str = "auto",
    ) -> dict:
        if not isinstance(message, str) or not message.strip():
            raise ValueError("Please enter a message to analyze.")
        if len(message) > 10000:
            raise ValueError("Please keep the message under 10,000 characters.")

        cleaned_message = clean_text(message)
        has_alphabetic_text = bool(re.search(r"[A-Za-z]", message))
        patterns = detect_patterns(message)
        ml = self.classifier.predict(message) if has_alphabetic_text else None

        weight = sum(item["weight"] for item in patterns)
        critical = any(
            item["key"] in {"otp_request", "credential_request", "threatening_language"}
            for item in patterns
        )
        ml_spam = ml["spam_score"] if ml else 0.0
        ml_ham = ml["ham_score"] if ml else 0.0

        # Context-aware three-way fusion:
        # - Critical patterns (OTP/credential theft/legal threats), combined high-weight
        #   patterns (weight >= 5), or strong ML spam evidence backed by patterns or >=0.85
        #   map to Likely Scam.
        # - Note: If ML alone is high (>=0.85) with ZERO contextual patterns (e.g., benign
        #   messages containing "free"/"win"/"urgent"), require >=0.92 for Likely Scam
        #   and otherwise classify conservatively as Suspicious.
        if critical or weight >= 5 or (ml and ml_spam >= LIKELY_SCAM_ML_THRESHOLD and (patterns or ml_spam >= 0.92)):
            label = "Likely Scam"
        elif (patterns and (weight >= 2 or (ml and ml_spam >= 0.35))) or (ml and ml_spam >= SUSPICIOUS_ML_THRESHOLD):
            label = "Suspicious"
        else:
            label = "Safe"

        # Compute system confidence in the selected classification (0-100).
        if ml:
            if label == "Likely Scam":
                raw_conf = max(ml_spam, min(0.97, 0.68 + weight * 0.05))
            elif label == "Suspicious":
                raw_conf = min(0.84, max(0.54, 0.48 + weight * 0.06 + ml_spam * 0.25))
            else:
                raw_conf = max(0.55, ml_ham - weight * 0.08)
            confidence = round(raw_conf * 100)
            confidence_note = "Model confidence score (not a statistically calibrated probability)."
        elif not has_alphabetic_text:
            confidence = 75 if label == "Safe" else 70
            confidence_note = "Rule-based confidence score (non-alphabetic input; ML text scoring skipped)."
        else:
            if label == "Likely Scam":
                confidence = min(95, 65 + weight * 5)
            elif label == "Suspicious":
                confidence = min(82, 55 + weight * 6)
            else:
                confidence = 70
            confidence_note = "Heuristic confidence score; ML model is not trained yet (not a probability)."

        reasons = list(dict.fromkeys(item["reason"] for item in patterns))
        if ml and ml_spam >= SUSPICIOUS_ML_THRESHOLD:
            reasons.append(
                f"The UCI dataset-trained ML classifier flagged spam-like language patterns (spam score: {ml_spam:.2f})."
            )
        if not has_alphabetic_text and not patterns:
            reasons = ["Message contains only numbers or symbols with no linguistic scam indicators."]
        elif not reasons:
            reasons = ["No strong scam indicators or high-risk linguistic patterns were detected."]

        advice_map = {
            "Likely Scam": (
                "Do not pay any money, click links, or share OTPs/passwords/personal details. "
                "Verify independently through the official university portal, campus IT helpdesk, or organization helpline."
            ),
            "Suspicious": (
                "Pause before acting. Confirm the request through an official campus office, registrar, or organization "
                "website, and never share OTPs, passwords, or payment details."
            ),
            "Safe": (
                "No significant warning signs were detected, though you should still verify "
                "unexpected financial, credential, or urgent requests through official channels."
            ),
        }
        advice = advice_map[label]

        triage_map = {
            "Likely Scam": {
                "priority": "High — Escalate & Warn",
                "helpdesk_action": (
                    "Advise the student not to reply, click links, or pay. If the message impersonates a campus "
                    "department or targets multiple students, escalate to Campus IT Security for a campus-wide advisory."
                ),
                "student_reply": (
                    f"Hi, our helpdesk reviewed the message you shared and flagged it as LIKELY SCAM "
                    f"({confidence}% confidence). Warning signs: {'; '.join(reasons)} "
                    "Please do not click any links, share OTPs/passwords, or make any payment. "
                    "If you already clicked a link or shared credentials, reset your campus password immediately and contact Campus IT Security."
                ),
            },
            "Suspicious": {
                "priority": "Medium — Verify Before Acting",
                "helpdesk_action": (
                    "Ask the student to pause and confirm the sender via the official campus directory, placement cell, "
                    "or service portal before responding or opening any link."
                ),
                "student_reply": (
                    f"Hi, our helpdesk reviewed the message you shared and flagged it as SUSPICIOUS "
                    f"({confidence}% confidence). Signals noticed: {'; '.join(reasons)} "
                    "Please do not share credentials or make payments until you verify this directly with the official department or website."
                ),
            },
            "Safe": {
                "priority": "Low — Routine / No Threat Found",
                "helpdesk_action": (
                    "No scam indicators were found. Remind the student to still double-check unexpected payment or "
                    "login requests through official campus channels."
                ),
                "student_reply": (
                    f"Hi, we reviewed the message you shared and it appears SAFE ({confidence}% confidence) with no significant "
                    "scam indicators detected. As a general precaution, always access portals via official bookmarks rather than unknown links."
                ),
            },
        }
        helpdesk_triage = triage_map[label]

        local_explanation = f"This message is classified as {label}. " + " ".join(reasons)
        explanation = local_explanation
        ai_provider_used = "Local rule-based explainer"

        if allow_external_ai:
            ai_text, provider = generate_ai_explanation(
                message, label, reasons, preferred_provider=preferred_ai_provider
            )
            if ai_text and provider:
                explanation = ai_text
                ai_provider_used = provider

        return {
            "classification": label,
            "confidence": int(max(0, min(100, confidence))),
            "confidence_note": confidence_note,
            "reasons": reasons,
            "explanation": explanation,
            "ai_provider_used": ai_provider_used,
            "phrases": patterns,
            "advice": advice,
            "helpdesk_triage": helpdesk_triage,
            "ml_available": self.classifier.available,
            "ml_scores": ml,
            "pattern_weight": weight,
            "cleaned_preview": cleaned_message,
            "similar_examples": self.retriever.search(message, k=3),
        }
