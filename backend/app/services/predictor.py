"""
Inference service.

Loads the trained classifier + TF-IDF vectorizer ONE TIME at process
start (module import), and reuses them for every request. Training
never happens here — see ml/train.py for that. If the model artifacts
are missing (the training script has not been run yet), the app keeps
running but every prediction request will clearly report that the
model is unavailable, per spec section 39.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Optional

import joblib
import numpy as np

from app.config import settings
from app.services.text_processor import prepare_email_text

logger = logging.getLogger("mailguard.predictor")

# The vectorizer trains on normalized pseudo-word tokens (see
# text_processor.py) so that patterns like URLs/amounts/repeated "!"
# generalize across emails. When surfacing these as "important terms"
# to a human, show the friendly label instead of the internal token.
DISPLAY_LABELS = {
    "urladdr": "link / URL",
    "emailaddr": "email address",
    "moneysymb": "currency amount",
    "numbr": "number",
    "multiexclaim": "repeated \"!\"",
    "multidollar": "repeated \"$\"",
}


def _display_term(term: str) -> str:
    words = term.split(" ")
    return " ".join(DISPLAY_LABELS.get(w, w) for w in words)


class ModelNotAvailableError(RuntimeError):
    """Raised when a prediction is requested but no trained model exists."""


class Predictor:
    def __init__(self) -> None:
        self.model = None
        self.vectorizer = None
        self.model_name: Optional[str] = None
        self.metrics: Optional[dict] = None
        self.load()

    # ------------------------------------------------------------------
    def load(self) -> None:
        """Attempt to load model + vectorizer + metrics from disk."""
        model_path = Path(settings.MODEL_PATH)
        vectorizer_path = Path(settings.VECTORIZER_PATH)
        metrics_path = Path(settings.METRICS_PATH)

        if model_path.exists() and vectorizer_path.exists():
            try:
                self.model = joblib.load(model_path)
                self.vectorizer = joblib.load(vectorizer_path)
                if metrics_path.exists():
                    self.metrics = json.loads(metrics_path.read_text())
                    self.model_name = self.metrics.get("selected_model")
                else:
                    self.model_name = type(self.model).__name__
                logger.info("Loaded model '%s' successfully.", self.model_name)
            except Exception:  # noqa: BLE001
                logger.exception("Failed to load model artifacts.")
                self.model = None
                self.vectorizer = None
        else:
            logger.warning(
                "Model artifacts not found at %s / %s. "
                "Run `python -m ml.train` from the backend/ directory to train a model.",
                model_path, vectorizer_path,
            )

    @property
    def is_available(self) -> bool:
        return self.model is not None and self.vectorizer is not None

    def reload(self) -> None:
        self.load()

    # ------------------------------------------------------------------
    def predict(self, subject: str, body: str) -> dict:
        if not self.is_available:
            raise ModelNotAvailableError(
                "ML model not found. Run the training script before starting analysis. "
                "From the backend/ directory run: python -m ml.train"
            )

        cleaned = prepare_email_text(subject, body)
        vector = self.vectorizer.transform([cleaned])

        proba = self.model.predict_proba(vector)[0]
        class_index = {cls: idx for idx, cls in enumerate(self.model.classes_)}
        spam_probability = float(proba[class_index.get("spam", 1)])
        ham_probability = float(proba[class_index.get("ham", 0)])

        prediction = "SPAM" if spam_probability >= ham_probability else "NOT SPAM"

        return {
            "prediction": prediction,
            "spam_probability": spam_probability,
            "ham_probability": ham_probability,
            "model": self.model_name or type(self.model).__name__,
            "vector": vector,
            "cleaned_text": cleaned,
        }

    # ------------------------------------------------------------------
    def top_contributing_terms(self, vector, top_k: int = 8) -> list[dict]:
        """
        Identify which words present in THIS email pushed the prediction
        toward spam vs. toward ham, using the model's own learned
        weights. This is a genuine per-email explanation (not a fixed
        template): only terms with a non-zero TF-IDF weight in the
        submitted email are considered.

        - Logistic Regression: contribution = tfidf_weight * coef_
        - Multinomial Naive Bayes: contribution = tfidf_weight *
          (log P(term|spam) - log P(term|ham))
        """
        if not self.is_available:
            return []

        feature_names = np.array(self.vectorizer.get_feature_names_out())
        nonzero_idx = vector.nonzero()[1]
        if len(nonzero_idx) == 0:
            return []

        tfidf_weights = np.asarray(vector[0, nonzero_idx].todense()).ravel()

        model_type = type(self.model).__name__
        if model_type == "LogisticRegression":
            class_index = {cls: idx for idx, cls in enumerate(self.model.classes_)}
            spam_row = 0 if len(self.model.classes_) == 2 and self.model.coef_.shape[0] == 1 else class_index.get("spam", 1)
            coefs = self.model.coef_[0] if self.model.coef_.shape[0] == 1 else self.model.coef_[spam_row]
            # For binary LogisticRegression with classes_ = ['ham','spam'] sorted
            # alphabetically, a single coef_ row represents the "spam" class by
            # convention of the positive class being classes_[1].
            term_weights = coefs[nonzero_idx] * tfidf_weights
        elif model_type == "MultinomialNB":
            class_index = {cls: idx for idx, cls in enumerate(self.model.classes_)}
            spam_log_prob = self.model.feature_log_prob_[class_index.get("spam", 1)]
            ham_log_prob = self.model.feature_log_prob_[class_index.get("ham", 0)]
            log_ratio = spam_log_prob - ham_log_prob
            term_weights = log_ratio[nonzero_idx] * tfidf_weights
        else:
            return []

        order = np.argsort(-np.abs(term_weights))[:top_k]
        results = []
        for i in order:
            idx = nonzero_idx[i]
            weight = float(term_weights[i])
            results.append({
                "term": _display_term(str(feature_names[idx])),
                "weight": round(weight, 5),
                "direction": "spam" if weight > 0 else "ham",
            })
        return results


# Singleton instance loaded once at import time (i.e. once per backend process)
predictor = Predictor()
