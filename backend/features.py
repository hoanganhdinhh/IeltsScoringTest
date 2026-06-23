import re
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin


LINKING_WORDS = [
    "however", "therefore", "moreover", "furthermore",
    "in addition", "for example", "for instance",
    "on the other hand", "as a result", "consequently",
    "firstly", "secondly", "finally", "overall",
    "in conclusion", "to conclude", "in summary"
]


COMPLEX_MARKERS = [
    "although", "because", "while", "whereas",
    "which", "that", "who", "when", "if",
    "despite", "even though"
]


class LinguisticFeatures(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        return self

    def transform(self, X):
        features = []

        for essay in X:
            essay = str(essay)
            essay_lower = essay.lower()

            words = re.findall(r"\b[a-zA-Z]+\b", essay_lower)
            sentences = re.split(r"[.!?]+", essay)
            sentences = [s.strip() for s in sentences if s.strip()]
            paragraphs = [p.strip() for p in essay.split("\n") if p.strip()]

            word_count = len(words)
            sentence_count = len(sentences)
            paragraph_count = len(paragraphs)
            unique_words = len(set(words))

            lexical_diversity = unique_words / word_count if word_count else 0
            avg_sentence_len = word_count / sentence_count if sentence_count else 0
            avg_word_len = np.mean([len(w) for w in words]) if words else 0

            linking_count = sum(essay_lower.count(w) for w in LINKING_WORDS)
            complex_count = sum(essay_lower.count(w) for w in COMPLEX_MARKERS)

            comma_count = essay.count(",")
            semicolon_count = essay.count(";")

            features.append([
                word_count,
                sentence_count,
                paragraph_count,
                lexical_diversity,
                avg_sentence_len,
                avg_word_len,
                linking_count,
                complex_count,
                comma_count,
                semicolon_count
            ])

        return np.array(features)