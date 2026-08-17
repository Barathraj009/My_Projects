from __future__ import annotations

import datetime as dt
import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import AnalysisHistory
from app.schemas import AnalyzeRequest, AnalyzeResponse
from app.services.explanation_service import build_indicators
from app.services.feature_analyzer import analyze_features
from app.services.predictor import ModelNotAvailableError, predictor
from app.utils.validators import sanitize_for_storage, validate_email_input

router = APIRouter(tags=["analysis"])


def _risk_level(spam_probability_pct: float) -> str:
    if spam_probability_pct <= settings.RISK_LOW_MAX:
        return "LOW"
    if spam_probability_pct <= settings.RISK_MEDIUM_MAX:
        return "MEDIUM"
    return "HIGH"


@router.post("/api/analyze", response_model=AnalyzeResponse)
def analyze_email(payload: AnalyzeRequest, db: Session = Depends(get_db)) -> AnalyzeResponse:
    validation = validate_email_input(payload.subject, payload.body)
    if not validation.valid:
        raise HTTPException(status_code=422, detail=validation.message)

    subject = sanitize_for_storage(payload.subject)
    body = sanitize_for_storage(payload.body)

    try:
        result = predictor.predict(subject, body)
    except ModelNotAvailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    features = analyze_features(subject, body)
    statistics = features.to_statistics_dict()

    spam_probability = result["spam_probability"]
    ham_probability = result["ham_probability"]
    prediction = result["prediction"]
    risk_level = _risk_level(round(spam_probability * 100, 2))

    indicators = build_indicators(features, prediction)
    important_terms = predictor.top_contributing_terms(result["vector"])

    now = dt.datetime.now(dt.timezone.utc)

    body_preview = body[: settings.HISTORY_BODY_PREVIEW_LENGTH]
    history_row = AnalysisHistory(
        subject=subject[:500],
        body_preview=body_preview,
        prediction=prediction,
        risk_level=risk_level,
        spam_probability=spam_probability,
        ham_probability=ham_probability,
        model=result["model"],
        indicators_json=json.dumps(indicators),
        important_terms_json=json.dumps(important_terms),
        statistics_json=json.dumps(statistics),
        created_at=now,
    )
    db.add(history_row)
    db.commit()
    db.refresh(history_row)

    # Keep the history table bounded for a local/portfolio app.
    total = db.query(AnalysisHistory).count()
    if total > settings.MAX_HISTORY_ITEMS:
        oldest = (
            db.query(AnalysisHistory)
            .order_by(AnalysisHistory.created_at.asc())
            .limit(total - settings.MAX_HISTORY_ITEMS)
            .all()
        )
        for row in oldest:
            db.delete(row)
        db.commit()

    return AnalyzeResponse(
        prediction=prediction,
        risk_level=risk_level,
        spam_probability=round(spam_probability, 4),
        ham_probability=round(ham_probability, 4),
        model=result["model"],
        statistics=statistics,
        indicators=indicators,
        important_terms=important_terms,
        analyzed_at=now,
        history_id=history_row.id,
    )
