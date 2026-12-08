"""Text cleaning and normalization utilities for ML classification and retrieval."""
import re


def clean_text(text: str) -> str:
    """Clean and normalize message text for TF-IDF feature extraction.

    Preserves meaningful scam indicators (URLs, currency symbols, numbers)
    via normalized tokens while stripping excessive whitespace and control chars.
    """
    if not isinstance(text, str):
        return ""
    cleaned = text.replace("\x00", " ").strip()
    cleaned = re.sub(r"https?://\S+|www\.\S+", " URL_TOKEN ", cleaned, flags=re.I)
    cleaned = re.sub(r"\b(?:bit\.ly|tinyurl\.com|t\.co|goo\.gl|rb\.gy)/\S+", " SHORT_URL_TOKEN ", cleaned, flags=re.I)
    cleaned = re.sub(r"[₹$£€]\s*\d[\d,]*(?:\.\d+)?", " CURRENCY_AMOUNT ", cleaned)
    cleaned = re.sub(r"\b\d{6,}\b", " LONG_NUMBER ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip()
