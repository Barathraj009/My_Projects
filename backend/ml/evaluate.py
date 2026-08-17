"""
ml/evaluate.py
================
Evaluation utilities shared with ml/train.py, and a standalone script
that re-evaluates the CURRENTLY SAVED model against the held-out test
split (same random seed as training, so the split is reproducible)
without retraining anything.

Run directly:
    cd backend
    python -m ml.evaluate
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from ml.train import RANDOM_SEED, TEST_SIZE, load_dataset, DATASET_PATH, MODELS_DIR  # noqa: E402


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray, y_proba: np.ndarray) -> dict:
    """
    y_true / y_pred are 0/1 arrays where 1 == spam.
    y_proba is the predicted probability of the spam class.
    """
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_proba)), 4),
        "confusion_matrix": {
            "true_negative": int(tn),
            "false_positive": int(fp),
            "false_negative": int(fn),
            "true_positive": int(tp),
        },
    }


def _main() -> None:
    classifier_path = MODELS_DIR / "classifier.joblib"
    vectorizer_path = MODELS_DIR / "vectorizer.joblib"
    metrics_path = MODELS_DIR / "metrics.json"

    if not classifier_path.exists() or not vectorizer_path.exists():
        print("No saved model found. Run `python -m ml.train` first.")
        return

    model = joblib.load(classifier_path)
    vectorizer = joblib.load(vectorizer_path)

    df = load_dataset(DATASET_PATH)
    _, test_df = train_test_split(
        df, test_size=TEST_SIZE, random_state=RANDOM_SEED, stratify=df["label"]
    )

    X_test = vectorizer.transform(test_df["clean_text"])
    y_test = (test_df["label"] == "spam").astype(int).to_numpy()

    class_index = {cls: idx for idx, cls in enumerate(model.classes_)}
    proba = model.predict_proba(X_test)[:, class_index["spam"]]
    preds = (proba >= 0.5).astype(int)

    metrics = compute_metrics(y_test, preds, proba)
    print(f"Re-evaluated saved model on held-out test split (n={len(test_df)}):")
    print(json.dumps(metrics, indent=2))

    if metrics_path.exists():
        existing = json.loads(metrics_path.read_text())
        existing["last_reevaluation"] = metrics
        metrics_path.write_text(json.dumps(existing, indent=2))
        print(f"\nSaved re-evaluation snapshot to {metrics_path}")


if __name__ == "__main__":
    _main()
