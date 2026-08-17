"""
Builds the "Why was this classified as SPAM / NOT SPAM?" explanation.

Every indicator below is conditioned on the ACTUAL measured
characteristics of the submitted email (from feature_analyzer.py) or
the model's own per-email term contributions (from predictor.py). No
indicator is emitted "by default" for every spam email — each one only
appears if its underlying condition is true for this specific email.
"""
from __future__ import annotations

from app.services.feature_analyzer import EmailFeatures

# Thresholds that decide whether a rule-based indicator is worth
# surfacing. Kept as named constants (not magic numbers) so they are
# easy to tune.
MIN_URLS_FOR_INDICATOR = 1
MIN_EXCLAIMS_FOR_INDICATOR = 3
MIN_CURRENCY_FOR_INDICATOR = 1
MIN_UPPERCASE_RATIO = 0.25
MIN_UPPERCASE_LETTERS = 8
MIN_SUSPICIOUS_KEYWORDS = 2


def build_indicators(features: EmailFeatures, prediction: str) -> list[str]:
    indicators: list[str] = []

    if features.urls >= MIN_URLS_FOR_INDICATOR:
        noun = "link" if features.urls == 1 else "links"
        indicators.append(f"Contains {features.urls} {noun} or embedded address(es)")

    if features.exclamation_marks >= MIN_EXCLAIMS_FOR_INDICATOR:
        indicators.append(
            f"Contains excessive urgency punctuation ({features.exclamation_marks} exclamation marks)"
        )

    if features.currency_symbols >= MIN_CURRENCY_FOR_INDICATOR:
        indicators.append(
            f"Contains suspicious monetary terms ({features.currency_symbols} currency mention(s))"
        )

    if (
        features.uppercase_ratio >= MIN_UPPERCASE_RATIO
        and features.capital_letters >= MIN_UPPERCASE_LETTERS
    ):
        indicators.append(
            f"Contains unusual capitalization ({round(features.uppercase_ratio * 100)}% uppercase letters)"
        )

    if features.suspicious_keywords >= MIN_SUSPICIOUS_KEYWORDS:
        sample = ", ".join(features.matched_keywords[:6])
        indicators.append(f"Contains promotional/urgency language: {sample}")
    elif features.suspicious_keywords == 1:
        indicators.append(
            f"Contains a phrase sometimes associated with spam: {features.matched_keywords[0]}"
        )

    if not indicators:
        if prediction == "SPAM":
            indicators.append(
                "The overall word pattern matches spam examples in the training data, "
                "even without an obvious single red flag."
            )
        else:
            indicators.append(
                "No strong promotional, urgency, or scam-style language patterns were detected."
            )

    return indicators


def build_summary_sentence(prediction: str, spam_probability: float) -> str:
    """
    A short, honest-language summary. Deliberately avoids describing the
    probability as certainty.
    """
    pct = round(spam_probability * 100)
    if prediction == "SPAM":
        if pct >= 85:
            return "This email has characteristics strongly associated with spam."
        return "This email has several characteristics commonly associated with spam."
    if pct <= 15:
        return "This email closely matches patterns typical of legitimate messages."
    return "This email is more consistent with legitimate messages than spam, but not with full certainty."
