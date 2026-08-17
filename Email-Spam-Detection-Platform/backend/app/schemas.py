"""Pydantic schemas shared between routes and services."""
from __future__ import annotations

import datetime as dt
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


# ---------------------------------------------------------------------
# Analyze
# ---------------------------------------------------------------------
class AnalyzeRequest(BaseModel):
    # These caps are intentionally generous (well above the application's
    # MAX_SUBJECT_LENGTH / MAX_BODY_LENGTH business limits in app/config.py).
    # They exist only as a hard backstop against pathological payloads;
    # the friendly "too long" message is produced by validators.py so the
    # user gets a clear reason instead of a generic schema error.
    subject: str = Field(default="", max_length=5000)
    body: str = Field(default="", max_length=200000)

    @field_validator("subject", "body")
    @classmethod
    def strip_value(cls, v: str) -> str:
        return v if v is None else v.strip("\ufeff")


class EmailStatistics(BaseModel):
    characters: int
    words: int
    sentences: int
    urls: int
    numbers: int
    exclamation_marks: int
    special_characters: int
    capital_letters: int
    currency_symbols: int
    suspicious_keywords: int


class ImportantTerm(BaseModel):
    term: str
    weight: float
    direction: str  # "spam" | "ham"


class AnalyzeResponse(BaseModel):
    prediction: str  # "SPAM" | "NOT SPAM"
    risk_level: str  # "LOW" | "MEDIUM" | "HIGH"
    spam_probability: float
    ham_probability: float
    model: str
    statistics: EmailStatistics
    indicators: list[str]
    important_terms: list[ImportantTerm]
    analyzed_at: dt.datetime
    history_id: Optional[int] = None


# ---------------------------------------------------------------------
# History
# ---------------------------------------------------------------------
class HistoryListItem(BaseModel):
    id: int
    subject: str
    body_preview: str
    prediction: str
    risk_level: str
    spam_probability: float
    model: str
    created_at: dt.datetime

    model_config = ConfigDict(from_attributes=True)


class HistoryDetailResponse(BaseModel):
    id: int
    subject: str
    body_preview: str
    prediction: str
    risk_level: str
    spam_probability: float
    ham_probability: float
    model: str
    indicators: list[str]
    important_terms: list[ImportantTerm]
    statistics: EmailStatistics
    created_at: dt.datetime

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------
# Model info
# ---------------------------------------------------------------------
class ConfusionMatrix(BaseModel):
    true_negative: int
    false_positive: int
    false_negative: int
    true_positive: int


class ModelMetrics(BaseModel):
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: float
    confusion_matrix: ConfusionMatrix


class ModelInfoResponse(BaseModel):
    model_config = {"protected_namespaces": ()}

    model_available: bool
    active_model: Optional[str] = None
    trained_at: Optional[str] = None
    dataset_source: Optional[str] = None
    dataset_size: Optional[int] = None
    spam_count: Optional[int] = None
    ham_count: Optional[int] = None
    vectorizer_config: Optional[dict] = None
    metrics: Optional[dict[str, ModelMetrics]] = None
    message: Optional[str] = None


# ---------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------
class HealthResponse(BaseModel):
    model_config = {"protected_namespaces": ()}

    status: str
    model_available: bool
    active_model: Optional[str] = None
    database_available: bool
