"""
Centralized configuration for MailGuard backend.

All values can be overridden with environment variables. See .env.example
in the backend/ directory for the full list of supported variables.
"""
from __future__ import annotations

import os
from pathlib import Path

# backend/ is the parent of app/
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings:
    # --- Paths -------------------------------------------------------
    MODEL_PATH: str = os.getenv("MODEL_PATH", str(BASE_DIR / "models" / "classifier.joblib"))
    VECTORIZER_PATH: str = os.getenv("VECTORIZER_PATH", str(BASE_DIR / "models" / "vectorizer.joblib"))
    METRICS_PATH: str = os.getenv("METRICS_PATH", str(BASE_DIR / "models" / "metrics.json"))
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'mailguard.db'}")

    # --- CORS ----------------------------------------------------------
    CORS_ORIGINS: list[str] = os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")

    # --- Input validation limits ---------------------------------------
    MAX_SUBJECT_LENGTH: int = int(os.getenv("MAX_SUBJECT_LENGTH", "500"))
    MAX_BODY_LENGTH: int = int(os.getenv("MAX_BODY_LENGTH", "20000"))

    # --- History storage --------------------------------------------
    HISTORY_BODY_PREVIEW_LENGTH: int = int(os.getenv("HISTORY_BODY_PREVIEW_LENGTH", "300"))
    MAX_HISTORY_ITEMS: int = int(os.getenv("MAX_HISTORY_ITEMS", "500"))

    # --- Risk level thresholds (application-level interpretation, NOT
    # a universal standard). Spam probability is a percentage 0-100.
    RISK_LOW_MAX: float = float(os.getenv("RISK_LOW_MAX", "30"))
    RISK_MEDIUM_MAX: float = float(os.getenv("RISK_MEDIUM_MAX", "69"))

    # --- Dataset source, surfaced on the /model page for transparency --
    DATASET_SOURCE: str = os.getenv(
        "DATASET_SOURCE",
        "Spam Mails Dataset (Enron email corpus + spam corpus), "
        "derived from Metsis, Androutsopoulos & Paliouras (2006).",
    )


settings = Settings()
