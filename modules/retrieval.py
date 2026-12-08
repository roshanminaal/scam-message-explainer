"""In-memory TF-IDF nearest examples from the static UCI dataset. No user messages are persisted."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from modules.text_cleaner import clean_text


class ExampleRetriever:
    def __init__(self, messages=None, labels=None):
        self.messages = messages or []
        self.labels = labels or []
        self.vectorizer = None
        self.matrix = None
        if self.messages:
            cleaned_corpus = [clean_text(m) for m in self.messages]
            self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, stop_words="english")
            self.matrix = self.vectorizer.fit_transform(cleaned_corpus)

    def search(self, message: str, k: int = 3) -> list[dict]:
        if self.matrix is None or not message.strip():
            return []
        cleaned_query = clean_text(message)
        if not cleaned_query:
            return []
        q = self.vectorizer.transform([cleaned_query])
        scores = cosine_similarity(q, self.matrix).ravel()
        ids = scores.argsort()[::-1][:k]
        return [
            {
                "message": self.messages[i],
                "label": self.labels[i],
                "similarity": float(scores[i]),
            }
            for i in ids
            if scores[i] > 0
        ]
