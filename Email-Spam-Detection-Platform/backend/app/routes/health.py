from __future__ import annotations

from fastapi import APIRouter
from sqlalchemy import text

from app.database import engine
from app.schemas import HealthResponse
from app.services.predictor import predictor

router = APIRouter(tags=["health"])


@router.get("/api/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    database_available = True
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:  # noqa: BLE001
        database_available = False

    return HealthResponse(
        status="ok" if predictor.is_available and database_available else "degraded",
        model_available=predictor.is_available,
        active_model=predictor.model_name,
        database_available=database_available,
    )
