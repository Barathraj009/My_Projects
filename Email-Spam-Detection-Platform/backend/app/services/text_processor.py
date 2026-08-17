"""
Reusable text preprocessing pipeline for MailGuard.

This module is imported by BOTH the offline training script
(ml/train.py) and the online inference service (app/services/predictor.py)
so that email text is normalized identically at train time and at
prediction time.

Design notes
------------
A naive "lowercase + strip punctuation" cleaner would destroy some of
the strongest spam signals (excessive "!!!", "$$$", raw URLs, email
addresses, ALL CAPS). Instead of stripping these out, we fold them
into stable pseudo-word tokens (e.g. a URL becomes "urladdr") so that
TF-IDF can still learn from *the presence of the pattern* without the
vocabulary exploding with one-off URLs/amounts that would never repeat
across emails. This is a standard technique used in classic spam
filters (e.g. replacing links/amounts/phone numbers with placeholder
tokens before vectorizing).

Raw counts of these signals (how many URLs, how many "!", etc.) are
computed separately in feature_analyzer.py from the *original*
uncleaned text, since that is what should be shown to the user in the
explanation UI.
"""
from __future__ import annotations

import re

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

# Keep a few words that carry meaning for spam detection even though a
# generic stopword list would drop them (negations, quantifiers).
_STOPWORDS_TO_KEEP = {"no", "not", "free", "now", "your", "you"}
STOPWORDS = ENGLISH_STOP_WORDS - _STOPWORDS_TO_KEEP

URL_PATTERN = re.compile(r"(https?://\S+|www\.\S+)", re.IGNORECASE)
EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
CURRENCY_PATTERN = re.compile(r"[$€£¥]\s?\d[\d,.]*|\b\d[\d,.]*\s?(usd|dollars|eur|gbp)\b", re.IGNORECASE)
MULTI_EXCLAIM_PATTERN = re.compile(r"!{2,}")
MULTI_DOLLAR_PATTERN = re.compile(r"\${2,}")
NUMBER_PATTERN = re.compile(r"\b\d+\b")
NON_ALNUM_PATTERN = re.compile(r"[^a-z0-9\s]")
WHITESPACE_PATTERN = re.compile(r"\s+")


def clean_for_vectorizer(text: str) -> str:
    """
    Normalize raw email text into a token stream suitable for TF-IDF.

    Pipeline:
      1. lowercase
      2. collapse repeated "!" -> ' multiexclaim ' token (preserves urgency signal)
      3. collapse repeated "$" -> ' multidollar ' token
      4. replace URLs -> ' urladdr ' token
      5. replace email addresses -> ' emailaddr ' token
      6. replace currency amounts -> ' moneysymb ' token
      7. replace standalone numbers -> ' numbr ' token
      8. strip remaining punctuation
      9. normalize whitespace
      10. remove stopwords (keeping a short allow-list of spam-relevant words)
    """
    if not text:
        return ""

    cleaned = text.lower()
    cleaned = MULTI_EXCLAIM_PATTERN.sub(" multiexclaim ", cleaned)
    cleaned = MULTI_DOLLAR_PATTERN.sub(" multidollar ", cleaned)
    cleaned = URL_PATTERN.sub(" urladdr ", cleaned)
    cleaned = EMAIL_PATTERN.sub(" emailaddr ", cleaned)
    cleaned = CURRENCY_PATTERN.sub(" moneysymb ", cleaned)
    cleaned = NUMBER_PATTERN.sub(" numbr ", cleaned)
    cleaned = NON_ALNUM_PATTERN.sub(" ", cleaned)
    cleaned = WHITESPACE_PATTERN.sub(" ", cleaned).strip()

    tokens = [tok for tok in cleaned.split(" ") if tok and tok not in STOPWORDS]
    return " ".join(tokens)


def combine_subject_body(subject: str, body: str) -> str:
    """
    Combine subject and body into one text blob for the model.
    The subject is repeated once for emphasis, since subject-line
    language ("You won a FREE prize!") is often highly predictive
    and would otherwise be diluted by a much longer body.
    """
    subject = (subject or "").strip()
    body = (body or "").strip()
    if subject and body:
        return f"{subject} {subject} {body}"
    return subject or body


def prepare_email_text(subject: str, body: str) -> str:
    """Full pipeline: combine subject+body, then clean for the vectorizer."""
    combined = combine_subject_body(subject, body)
    return clean_for_vectorizer(combined)
