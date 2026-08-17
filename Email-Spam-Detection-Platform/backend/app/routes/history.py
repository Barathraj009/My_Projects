from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AnalysisHistory
from app.schemas import HistoryDetailResponse, HistoryListItem

router = APIRouter(tags=["history"])


@router.get("/api/history", response_model=list[HistoryListItem])
def list_history(limit: int = 50, offset: int = 0, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 200))
    rows = (
        db.query(AnalysisHistory)
        .order_by(AnalysisHistory.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return rows


@router.get("/api/history/{item_id}", response_model=HistoryDetailResponse)
def get_history_item(item_id: int, db: Session = Depends(get_db)):
    row = db.query(AnalysisHistory).filter(AnalysisHistory.id == item_id).first()
    if row is None:
        raise HTTPException(status_code=404, detail="History item not found.")

    return HistoryDetailResponse(
        id=row.id,
        subject=row.subject,
        body_preview=row.body_preview,
        prediction=row.prediction,
        risk_level=row.risk_level,
        spam_probability=row.spam_probability,
        ham_probability=row.ham_probability,
        model=row.model,
        indicators=json.loads(row.indicators_json or "[]"),
        important_terms=json.loads(row.important_terms_json or "[]"),
        statistics=json.loads(row.statistics_json or "{}"),
        created_at=row.created_at,
    )


@router.delete("/api/history/{item_id}")
def delete_history_item(item_id: int, db: Session = Depends(get_db)):
    row = db.query(AnalysisHistory).filter(AnalysisHistory.id == item_id).first()
    if row is None:
        raise HTTPException(status_code=404, detail="History item not found.")
    db.delete(row)
    db.commit()
    return {"deleted": True, "id": item_id}
