"""Loads the locally trained pipeline and metrics; never fabricates model predictions."""
import json
from pathlib import Path
import joblib

from modules.text_cleaner import clean_text

MODEL_DIR = Path(__file__).parent / "saved_model"
MODEL_PATH = MODEL_DIR / "sms_classifier.joblib"
METRICS_PATH = MODEL_DIR / "metrics.json"


class ScamClassifier:
    def __init__(self):
        self.pipeline = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None

    @property
    def available(self) -> bool:
        return self.pipeline is not None

    def predict(self, message: str):
        if self.pipeline is None:
            return None
        cleaned = clean_text(message)
        if not cleaned:
            return {"spam_score": 0.0, "ham_score": 1.0}
        probs = self.pipeline.predict_proba([cleaned])[0]
        classes = list(self.pipeline.classes_)
        spam_idx = classes.index("spam")
        ham_idx = classes.index("ham")
        return {
            "spam_score": float(probs[spam_idx]),
            "ham_score": float(probs[ham_idx]),
        }

    @staticmethod
    def load_metrics():
        if METRICS_PATH.exists():
            return json.loads(METRICS_PATH.read_text(encoding="utf-8"))
        return None
