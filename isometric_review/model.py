"""Text suggestions only. The numerical limits are never model inputs."""
import csv
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB


class FamilyModel:
    """Learn a routing suggestion from short, manually labelled descriptions."""

    def __init__(self, training=Path(__file__).with_name("training.csv")):
        with training.open(encoding="utf-8", newline="") as stream:
            records = list(csv.DictReader(stream))
        self.vectorizer = TfidfVectorizer()
        features = self.vectorizer.fit_transform(row["description"] for row in records)
        self.model = MultinomialNB(alpha=0.15).fit(features, [r["family"] for r in records])

    def suggest(self, description):
        features = self.vectorizer.transform([description])
        if not features.nnz:
            return "Unknown"
        return str(self.model.predict(features)[0])


def closest_key(printed, labels):
    """Suggest a possible key on the same sheet, never silently remap it."""
    if not printed:
        return ""
    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
    indexed = vectorizer.fit_transform(labels.values())
    scores = (vectorizer.transform([printed]) @ indexed.T).toarray()[0]
    # TF–IDF vectors are L2-normalised, so these are cosine similarities.
    if scores.max() < 0.45 or (scores == scores.max()).sum() != 1:
        return ""
    return list(labels)[int(scores.argmax())]
