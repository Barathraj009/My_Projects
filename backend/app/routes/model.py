from __future__ import annotations

from fastapi import APIRouter

from app.schemas import ModelInfoResponse
from app.services.predictor import predictor

router = APIRouter(tags=["model"])


@router.get("/api/model-info", response_model=ModelInfoResponse)
def model_info() -> ModelInfoResponse:
    if not predictor.is_available or not predictor.metrics:
        return ModelInfoResponse(
            model_available=False,
            message=(
                "Model metrics unavailable. Train the model first by running "
                "`python -m ml.train` from the backend/ directory."
            ),
        )

    metrics = predictor.metrics
    dataset = metrics.get("dataset", {})

    return ModelInfoResponse(
        model_available=True,
        active_model=metrics.get("selected_model"),
        trained_at=metrics.get("trained_at"),
        dataset_source=dataset.get("source"),
        dataset_size=dataset.get("num_samples"),
        spam_count=dataset.get("num_spam"),
        ham_count=dataset.get("num_ham"),
        vectorizer_config=metrics.get("vectorizer"),
        metrics=metrics.get("models"),
    )
