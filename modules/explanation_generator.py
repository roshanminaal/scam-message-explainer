"""Optional LLM explanation generator supporting Google Gemini and Groq APIs.

The UI must disclose third-party transmission before calling external APIs.
Core classification never depends on external APIs.
"""
import os
import re
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def _minimize_for_external_llm(message: str) -> str:
    """Redact obvious long account/phone numbers and emails before external API call."""
    minimized = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", "[REDACTED_EMAIL]", message)
    minimized = re.sub(r"\b\d{10,}\b", "[REDACTED_NUMBER]", minimized)
    return minimized


def get_configured_providers() -> list[str]:
    """Return configured external LLM provider names based on environment variables."""
    providers = []
    if os.getenv("GEMINI_API_KEY", "").strip():
        providers.append("Gemini")
    if os.getenv("GROQ_API_KEY", "").strip():
        providers.append("Groq")
    return providers


def _build_prompt(message: str, classification: str, reasons: list[str]) -> str:
    safe_message = _minimize_for_external_llm(message)
    return (
        "You are a cybersecurity assistant for students and campus helpdesk staff. Explain the message's scam warning signs "
        "in clear, plain language (2-3 short sentences). Do not invent evidence not present in the "
        "message or reasons, and do not contradict or override the given classification. "
        f"Classification: {classification}. Detected reasons: {reasons}. "
        f"Message: {safe_message!r}."
    )


def _call_gemini(prompt: str, api_key: str) -> str | None:
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash").strip() or "gemini-3.5-flash"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    response = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=12)
    response.raise_for_status()
    data = response.json()
    return data["candidates"][0]["content"]["parts"][0]["text"].strip()


def _call_groq(prompt: str, api_key: str) -> str | None:
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "max_tokens": 200,
    }
    response = requests.post(url, headers=headers, json=payload, timeout=12)
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"].strip()


def generate_ai_explanation(
    message: str, classification: str, reasons: list[str], preferred_provider: str = "auto"
) -> tuple[str | None, str | None]:
    """Generate a plain-language explanation using Gemini or Groq if configured.

    Returns (explanation_text, provider_used) or (None, None) on fallback.
    """
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    prompt = _build_prompt(message, classification, reasons)

    order = []
    if preferred_provider == "Groq":
        order = [("Groq", groq_key, _call_groq), ("Gemini", gemini_key, _call_gemini)]
    else:
        order = [("Gemini", gemini_key, _call_gemini), ("Groq", groq_key, _call_groq)]

    for name, key, caller in order:
        if not key:
            continue
        try:
            text = caller(prompt, key)
            if text:
                return text, name
        except Exception:
            continue
    return None, None


def generate_explanation(message: str, classification: str, reasons: list[str]) -> str | None:
    """Backward-compatible wrapper returning only the generated explanation text."""
    text, _ = generate_ai_explanation(message, classification, reasons)
    return text
