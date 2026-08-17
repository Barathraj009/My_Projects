"""
ml/train.py
============
Offline training pipeline for MailGuard.

    Dataset -> clean -> split (80/20, stratified) -> TF-IDF ->
    train Naive Bayes -> train Logistic Regression -> evaluate both ->
    select best by F1 -> save model + vectorizer + metrics.json

Run:
    cd backend
    python -m ml.train

Requires the CSV dataset at ml/data/spam_dataset.csv with columns:
    label,text          (label is exactly "spam" or "ham")

This script is intentionally kept separate from the FastAPI inference
code (app/services/predictor.py just loads whatever this script saves).
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.services.text_processor import clean_for_vectorizer  # noqa: E402

# ---------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------
RANDOM_SEED = 42
TEST_SIZE = 0.2

DATASET_PATH = BACKEND_DIR / "ml" / "data" / "spam_dataset.csv"
MODELS_DIR = BACKEND_DIR / "models"

DATASET_SOURCE = (
    "Spam Mails Dataset — real email text drawn from the Enron email corpus "
    "(ham) combined with the Metsis/Androutsopoulos/Paliouras 2006 spam "
    "corpus (spam). Distributed publicly for spam-classification research "
    "and commonly mirrored on Kaggle/GitHub as `spam_ham_dataset.csv`. "
    "Deduplicated and reformatted to the label,text schema for this project."
)

TFIDF_CONFIG = dict(
    max_features=5000,
    ngram_range=(1, 2),
    min_df=2,
    max_df=0.95,
    sublinear_tf=True,
)


# ---------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------
def load_dataset(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {path}. Provide a CSV with columns: label,text "
            "(label must be 'spam' or 'ham')."
        )

    df = pd.read_csv(path)
    if not {"label", "text"}.issubset(df.columns):
        raise ValueError("Dataset CSV must contain 'label' and 'text' columns.")

    df["label"] = df["label"].astype(str).str.strip().str.lower()
    df = df[df["label"].isin(["spam", "ham"])].copy()
    df["text"] = df["text"].astype(str)
    df = df[df["text"].str.strip().str.len() > 0]
    df = df.drop_duplicates(subset=["text"]).reset_index(drop=True)

    df["clean_text"] = df["text"].apply(clean_for_vectorizer)
    df = df[df["clean_text"].str.len() > 0].reset_index(drop=True)

    return df


# ---------------------------------------------------------------------
# Training
# ---------------------------------------------------------------------
def train_and_select_model():
    from ml.evaluate import compute_metrics

    print(f"Loading dataset from {DATASET_PATH} ...")
    df = load_dataset(DATASET_PATH)
    print(f"Loaded {len(df)} labeled emails "
          f"({(df['label'] == 'spam').sum()} spam / {(df['label'] == 'ham').sum()} ham)")

    train_df, test_df = train_test_split(
        df, test_size=TEST_SIZE, random_state=RANDOM_SEED, stratify=df["label"]
    )
    print(f"Train: {len(train_df)}  Test: {len(test_df)}  (stratified 80/20, seed={RANDOM_SEED})")

    vectorizer = TfidfVectorizer(**TFIDF_CONFIG)
    X_train = vectorizer.fit_transform(train_df["clean_text"])
    X_test = vectorizer.transform(test_df["clean_text"])

    y_train = (train_df["label"] == "spam").astype(int).to_numpy()
    y_test = (test_df["label"] == "spam").astype(int).to_numpy()

    candidates = {
        "Naive Bayes": MultinomialNB(alpha=0.5),
        "Logistic Regression": LogisticRegression(
            max_iter=1000, C=3.0, class_weight="balanced", random_state=RANDOM_SEED
        ),
    }

    all_metrics: dict[str, dict] = {}
    fitted_models: dict[str, object] = {}

    for name, estimator in candidates.items():
        print(f"\nTraining {name} ...")
        # Fit using string labels so estimator.classes_ == ['ham', 'spam']
        estimator.fit(X_train, train_df["label"].to_numpy())
        fitted_models[name] = estimator

        class_index = {cls: idx for idx, cls in enumerate(estimator.classes_)}
        proba = estimator.predict_proba(X_test)[:, class_index["spam"]]
        preds = (proba >= 0.5).astype(int)

        metrics = compute_metrics(y_test, preds, proba)
        all_metrics[name] = metrics
        print(f"{name}: accuracy={metrics['accuracy']} precision={metrics['precision']} "
              f"recall={metrics['recall']} f1={metrics['f1_score']} roc_auc={metrics['roc_auc']}")

    # --- Model selection: best F1-score on the spam class -------------
    best_name = max(all_metrics, key=lambda n: all_metrics[n]["f1_score"])
    best_model = fitted_models[best_name]
    print(f"\nSelected model (highest F1-score): {best_name}")

    # --- Persist artifacts ---------------------------------------------
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_model, MODELS_DIR / "classifier.joblib")
    joblib.dump(vectorizer, MODELS_DIR / "vectorizer.joblib")

    metrics_payload = {
        "selected_model": best_name,
        "selection_criterion": "highest F1-score on held-out test split",
        "trained_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "random_seed": RANDOM_SEED,
        "test_size": TEST_SIZE,
        "dataset": {
            "source": DATASET_SOURCE,
            "num_samples": int(len(df)),
            "num_spam": int((df["label"] == "spam").sum()),
            "num_ham": int((df["label"] == "ham").sum()),
            "num_train": int(len(train_df)),
            "num_test": int(len(test_df)),
        },
        "vectorizer": {
            "max_features": TFIDF_CONFIG["max_features"],
            "ngram_range": list(TFIDF_CONFIG["ngram_range"]),
            "min_df": TFIDF_CONFIG["min_df"],
            "max_df": TFIDF_CONFIG["max_df"],
            "vocabulary_size": len(vectorizer.vocabulary_),
        },
        "models": {
            "naive_bayes": all_metrics["Naive Bayes"],
            "logistic_regression": all_metrics["Logistic Regression"],
        },
    }
    metrics_path = MODELS_DIR / "metrics.json"
    metrics_path.write_text(json.dumps(metrics_payload, indent=2))

    print(f"\nSaved:\n  {MODELS_DIR / 'classifier.joblib'}\n  {MODELS_DIR / 'vectorizer.joblib'}\n  {metrics_path}")
    return best_name, all_metrics


if __name__ == "__main__":
    train_and_select_model()
