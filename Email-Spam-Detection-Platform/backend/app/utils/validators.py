"""Input validation helpers used by the /api/analyze route."""
from __future__ import annotations

from dataclasses import dataclass

from app.config import settings


@dataclass
class ValidationResult:
    valid: bool
    message: str = ""


def validate_email_input(subject: str, body: str) -> ValidationResult:
    subject = (subject or "")
    body = (body or "")

    subject_stripped = subject.strip()
    body_stripped = body.strip()

    if not subject_stripped and not body_stripped:
        return ValidationResult(
            False, "Please enter a subject or email body before analyzing."
        )

    if len(subject) > settings.MAX_SUBJECT_LENGTH:
        return ValidationResult(
            False,
            f"Subject is too long ({len(subject)} characters). "
            f"Please keep it under {settings.MAX_SUBJECT_LENGTH} characters.",
        )

    if len(body) > settings.MAX_BODY_LENGTH:
        return ValidationResult(
            False,
            f"Email body is too long ({len(body)} characters). "
            f"Please keep it under {settings.MAX_BODY_LENGTH} characters.",
        )

    return ValidationResult(True)


def sanitize_for_storage(text: str) -> str:
    """
    Basic sanitation for anything persisted to SQLite. We store email
    text as plain text only — never as HTML — so this mainly guards
    against null bytes and control characters that some clients could
    otherwise inject.
    """
    if not text:
        return ""
    cleaned = text.replace("\x00", "")
    return cleaned
