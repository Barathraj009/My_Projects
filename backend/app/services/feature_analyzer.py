"""
Extracts simple, interpretable statistics from the RAW (uncleaned)
email text. These numbers power the "Email Statistics" card and feed
the rule-based half of the explanation service.

Important: these features are informational only. The ML model
(TF-IDF + Naive Bayes / Logistic Regression) remains the sole
component that produces the SPAM / NOT SPAM prediction. An email is
never classified as spam solely because it matches a keyword here.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, asdict

from app.services.text_processor import (
    URL_PATTERN,
    EMAIL_PATTERN,
    CURRENCY_PATTERN,
    NUMBER_PATTERN,
)

SENTENCE_SPLIT_PATTERN = re.compile(r"[.!?]+(?:\s|$)")
WORD_PATTERN = re.compile(r"\b\w+\b")
SPECIAL_CHAR_PATTERN = re.compile(r"[^a-zA-Z0-9\s]")

# Suspicious keyword list (section 17 of the spec). These support the
# explanation UI only — they never solely decide the prediction.
SUSPICIOUS_KEYWORDS = [
    "free", "winner", "congratulations", "prize", "urgent", "offer",
    "click", "claim", "money", "reward", "discount", "loan", "lottery",
    "password", "verify", "account", "act now", "limited time",
    "risk-free", "guarantee", "cash", "credit", "bonus", "unsubscribe",
]


@dataclass
class EmailFeatures:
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
    matched_keywords: list[str]
    uppercase_ratio: float
    url_matches: list[str]

    def to_statistics_dict(self) -> dict:
        d = asdict(self)
        # Public API only needs the numeric statistics, not internal detail lists
        return {
            "characters": d["characters"],
            "words": d["words"],
            "sentences": d["sentences"],
            "urls": d["urls"],
            "numbers": d["numbers"],
            "exclamation_marks": d["exclamation_marks"],
            "special_characters": d["special_characters"],
            "capital_letters": d["capital_letters"],
            "currency_symbols": d["currency_symbols"],
            "suspicious_keywords": d["suspicious_keywords"],
        }


def analyze_features(subject: str, body: str) -> EmailFeatures:
    text = f"{subject or ''} {body or ''}".strip()

    characters = len(text)
    words = len(WORD_PATTERN.findall(text))
    sentences = len([s for s in SENTENCE_SPLIT_PATTERN.split(text) if s.strip()]) if text else 0
    url_matches = URL_PATTERN.findall(text)
    urls = len(url_matches)
    email_addrs = len(EMAIL_PATTERN.findall(text))
    numbers = len(NUMBER_PATTERN.findall(text))
    exclamation_marks = text.count("!")
    special_characters = len(SPECIAL_CHAR_PATTERN.findall(text))
    capital_letters = sum(1 for ch in text if ch.isupper())
    currency_symbols = len(CURRENCY_PATTERN.findall(text))

    lowered = text.lower()
    matched_keywords = sorted({kw for kw in SUSPICIOUS_KEYWORDS if kw in lowered})

    letters = sum(1 for ch in text if ch.isalpha())
    uppercase_ratio = (capital_letters / letters) if letters else 0.0

    return EmailFeatures(
        characters=characters,
        words=words,
        sentences=sentences,
        urls=urls + email_addrs,
        numbers=numbers,
        exclamation_marks=exclamation_marks,
        special_characters=special_characters,
        capital_letters=capital_letters,
        currency_symbols=currency_symbols,
        suspicious_keywords=len(matched_keywords),
        matched_keywords=matched_keywords,
        uppercase_ratio=round(uppercase_ratio, 4),
        url_matches=url_matches,
    )
