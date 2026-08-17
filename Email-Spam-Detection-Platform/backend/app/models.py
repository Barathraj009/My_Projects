"""ORM models for MailGuard."""
from __future__ import annotations

import datetime as dt

from sqlalchemy import DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class AnalysisHistory(Base):
    """
    A single stored analysis result.

    Only a truncated preview of the email body is stored (see
    HISTORY_BODY_PREVIEW_LENGTH in app/config.py) — this is a local
    portfolio application, not a mailbox, so we avoid retaining full
    email bodies indefinitely.
    """

    __tablename__ = "analysis_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    subject: Mapped[str] = mapped_column(String(500), default="")
    body_preview: Mapped[str] = mapped_column(Text, default="")
    prediction: Mapped[str] = mapped_column(String(20))
    risk_level: Mapped[str] = mapped_column(String(20))
    spam_probability: Mapped[float] = mapped_column(Float)
    ham_probability: Mapped[float] = mapped_column(Float)
    model: Mapped[str] = mapped_column(String(100))
    indicators_json: Mapped[str] = mapped_column(Text, default="[]")
    important_terms_json: Mapped[str] = mapped_column(Text, default="[]")
    statistics_json: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime, default=lambda: dt.datetime.now(dt.timezone.utc)
    )
