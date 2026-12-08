"""Train and evaluate the SMS spam classifier on the UCI SMS Spam Collection."""
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from modules.text_cleaner import clean_text

DATA = ROOT / "data" / "SMSSpamCollection"
OUT = ROOT / "models" / "saved_model"

LIKELY_SCAM_ML_THRESHOLD = 0.85
SUSPICIOUS_ML_THRESHOLD = 0.45


def validate_thresholds(y_true, spam_probs) -> dict:
    """Validate the three-class ML probability bands against held-out test labels."""
    bands = {"Safe": {"ham": 0, "spam": 0}, "Suspicious": {"ham": 0, "spam": 0}, "Likely Scam": {"ham": 0, "spam": 0}}
    for true_label, prob in zip(y_true, spam_probs):
        if prob >= LIKELY_SCAM_ML_THRESHOLD:
            band = "Likely Scam"
        elif prob >= SUSPICIOUS_ML_THRESHOLD:
            band = "Suspicious"
        else:
            band = "Safe"
        bands[band][true_label] += 1
    return {
        "likely_scam_threshold": LIKELY_SCAM_ML_THRESHOLD,
        "suspicious_threshold": SUSPICIOUS_ML_THRESHOLD,
        "held_out_band_distribution": bands,
    }


def main():
    if not DATA.exists():
        raise SystemExit(
            "Dataset missing. Download UCI SMS Spam Collection and place the extracted "
            "SMSSpamCollection file at data/SMSSpamCollection. See data/README.md"
        )

    df_raw = pd.read_csv(DATA, sep="\t", header=None, names=["label", "message"], encoding="utf-8")
    raw_rows = len(df_raw)
    df = df_raw.dropna().drop_duplicates().copy()
    df["label"] = df["label"].str.lower().str.strip()
    df = df[df["label"].isin(["ham", "spam"])].copy()
    df["cleaned_message"] = df["message"].apply(clean_text)

    X_train, X_test, y_train, y_test = train_test_split(
        df["cleaned_message"],
        df["label"],
        test_size=0.2,
        random_state=42,
        stratify=df["label"],
    )

    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                strip_accents="unicode",
                ngram_range=(1, 2),
                min_df=2,
                max_features=12000,
                sublinear_tf=True,
                stop_words="english",
            ),
        ),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)),
    ])

    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    probs = model.predict_proba(X_test)
    spam_idx = list(model.classes_).index("spam")
    spam_probs = probs[:, spam_idx]

    threshold_validation = validate_thresholds(y_test, spam_probs)

    metrics = {
        "accuracy": float(accuracy_score(y_test, pred)),
        "precision_spam": float(precision_score(y_test, pred, pos_label="spam", zero_division=0)),
        "recall_spam": float(recall_score(y_test, pred, pos_label="spam", zero_division=0)),
        "f1_spam": float(f1_score(y_test, pred, pos_label="spam", zero_division=0)),
        "macro_f1": float(f1_score(y_test, pred, average="macro", zero_division=0)),
        "confusion_matrix_labels": ["ham", "spam"],
        "confusion_matrix": confusion_matrix(y_test, pred, labels=["ham", "spam"]).tolist(),
        "classification_report": classification_report(y_test, pred, zero_division=0, output_dict=True),
        "raw_dataset_rows": int(raw_rows),
        "dataset_rows_deduplicated": int(len(df)),
        "ham_rows": int((df["label"] == "ham").sum()),
        "spam_rows": int((df["label"] == "spam").sum()),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "threshold_validation": threshold_validation,
    }

    OUT.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, OUT / "sms_classifier.joblib")
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
