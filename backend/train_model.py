# import os
# import joblib
# import pandas as pd

# from sklearn.model_selection import train_test_split
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.metrics import mean_absolute_error, cohen_kappa_score
# from sklearn.pipeline import Pipeline
# from xgboost import XGBRegressor


# DATA_PATH = "../data/ielts_writing_dataset.csv"
# MODEL_PATH = "models/xgb_ielts_model.pkl"


# def round_band(score):
#     score = max(0, min(9, float(score)))
#     return round(score * 2) / 2


# def qwk_score(y_true, y_pred):
#     y_true_band = [int(round_band(x) * 2) for x in y_true]
#     y_pred_band = [int(round_band(x) * 2) for x in y_pred]
#     return cohen_kappa_score(y_true_band, y_pred_band, weights="quadratic")


# def main():
#     os.makedirs("models", exist_ok=True)

#     df = pd.read_csv(DATA_PATH)

#     df = df[["Essay", "Overall"]].dropna()
#     df["Essay"] = df["Essay"].astype(str)
#     df["Overall"] = df["Overall"].astype(float)

#     X = df["Essay"]
#     y = df["Overall"]

#     X_train, X_test, y_train, y_test = train_test_split(
#         X,
#         y,
#         test_size=0.2,
#         random_state=42
#     )

#     model = Pipeline([
#         ("tfidf", TfidfVectorizer(
#             max_features=10000,
#             ngram_range=(1, 2),
#             stop_words="english"
#         )),
#         ("xgb", XGBRegressor(
#             n_estimators=300,
#             max_depth=5,
#             learning_rate=0.05,
#             objective="reg:squarederror",
#             random_state=42
#         ))
#     ])

#     model.fit(X_train, y_train)

#     preds = model.predict(X_test)
#     preds = [round_band(x) for x in preds]

#     mae = mean_absolute_error(y_test, preds)
#     qwk = qwk_score(y_test, preds)

#     print("MAE:", mae)
#     print("QWK:", qwk)

#     joblib.dump(model, MODEL_PATH)
#     print("Model saved:", MODEL_PATH)


# if __name__ == "__main__":
#     main()


import os
import re
import joblib
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import mean_absolute_error, cohen_kappa_score
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.base import BaseEstimator, TransformerMixin
from xgboost import XGBRegressor
from features import LinguisticFeatures


DATA_PATH = "../data/ielts_writing_dataset.csv"
MODEL_PATH = "models/xgb_ielts_model.pkl"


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


def round_band(score):
    score = max(0, min(9, float(score)))
    return round(score * 2) / 2


def qwk_score(y_true, y_pred):
    y_true_band = [int(round_band(x) * 2) for x in y_true]
    y_pred_band = [int(round_band(x) * 2) for x in y_pred]
    return cohen_kappa_score(y_true_band, y_pred_band, weights="quadratic")


def main():
    os.makedirs("models", exist_ok=True)

    df = pd.read_csv(DATA_PATH)

    df = df[["Essay", "Overall"]].dropna()
    df["Essay"] = df["Essay"].astype(str)
    df["Overall"] = df["Overall"].astype(float)

    X = df["Essay"]
    y = df["Overall"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        # stratify=y
    )

    model = Pipeline([
        ("features", FeatureUnion([
            ("tfidf", TfidfVectorizer(
                max_features=15000,
                ngram_range=(1, 3),
                stop_words="english",
                min_df=2
            )),
            ("linguistic", LinguisticFeatures())
        ])),
        ("xgb", XGBRegressor(
            n_estimators=500,
            max_depth=4,
            learning_rate=0.03,
            subsample=0.9,
            colsample_bytree=0.9,
            objective="reg:squarederror",
            random_state=42
        ))
    ])

    model.fit(X_train, y_train)

    preds_raw = model.predict(X_test)
    preds = [round_band(x) for x in preds_raw]

    mae = mean_absolute_error(y_test, preds)
    qwk = qwk_score(y_test, preds)

    print("MAE:", mae)
    print("QWK:", qwk)

    joblib.dump(model, MODEL_PATH)
    print("Model saved:", MODEL_PATH)


if __name__ == "__main__":
    main()