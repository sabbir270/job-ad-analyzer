"""Predict the role category of a job ad (Backend, DevOps, Data/AI, Network) with scikit-learn.

Pipeline: TF-IDF turns text into numeric features -> Logistic Regression learns which words
belong to which role. Evaluated with stratified k-fold cross-validation.
"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline


def build_pipeline() -> Pipeline:
    return Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
    ])


def _text(df: pd.DataFrame) -> pd.Series:
    return df["title"] + " " + df["description"]


def evaluate(df: pd.DataFrame, folds: int = 5) -> str:
    """Cross-validated classification report (precision / recall / F1 per role)."""
    labelled = df.dropna(subset=["role"])
    cv = StratifiedKFold(n_splits=folds, shuffle=True, random_state=42)
    pred = cross_val_predict(build_pipeline(), _text(labelled), labelled["role"], cv=cv)
    return classification_report(labelled["role"], pred, zero_division=0)


def train(df: pd.DataFrame, model_path: str | Path = "models/role_classifier.joblib") -> Pipeline:
    labelled = df.dropna(subset=["role"])
    model = build_pipeline().fit(_text(labelled), labelled["role"])
    Path(model_path).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    return model


def predict(model: Pipeline, df: pd.DataFrame) -> pd.Series:
    return pd.Series(model.predict(_text(df)), index=df.index, name="predicted_role")
