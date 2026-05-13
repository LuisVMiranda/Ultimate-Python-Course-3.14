from __future__ import annotations

import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


@dataclass(frozen=True)
class IssuedToken:
    token: str
    purpose: str
    subject: str
    expires_at: datetime


def issue_token(subject: str, purpose: str, lifetime_minutes: int = 20) -> IssuedToken:
    if not subject.strip():
        raise ValueError("subject is required")
    if purpose not in {"password_reset", "email_confirm", "invite"}:
        raise ValueError("unsupported token purpose")
    if not 1 <= lifetime_minutes <= 60:
        raise ValueError("token lifetime must be between 1 and 60 minutes")

    token = secrets.token_urlsafe(32)
    return IssuedToken(
        token=token,
        purpose=purpose,
        subject=subject.strip().lower(),
        expires_at=datetime.now(UTC) + timedelta(minutes=lifetime_minutes),
    )


def redacted_token_preview(token: str) -> str:
    if len(token) <= 8:
        return "[REDACTED]"
    return f"{token[:4]}...[REDACTED]...{token[-4:]}"


if __name__ == "__main__":
    issued = issue_token("learner@example.com", "password_reset")
    print(f"Send this token through the approved private channel: {issued.token}")
    print(f"Safe log preview: {redacted_token_preview(issued.token)}")
    print(f"Purpose: {issued.purpose}; expires: {issued.expires_at.isoformat()}")
