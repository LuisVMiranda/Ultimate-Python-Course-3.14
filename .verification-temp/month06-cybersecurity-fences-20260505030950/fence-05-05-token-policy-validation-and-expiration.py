from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta


@dataclass(frozen=True)
class TokenRecord:
    token_id: str
    subject: str
    purpose: str
    expires_at: datetime
    used_at: datetime | None = None
    revoked: bool = False


@dataclass(frozen=True)
class PolicyDecision:
    allowed: bool
    internal_reason: str
    public_message: str = "token is invalid or expired"


ALLOWED_PURPOSES = {"password_reset", "email_confirm", "invite"}


def validate_token_policy(record: TokenRecord, expected_purpose: str, now: datetime) -> PolicyDecision:
    if expected_purpose not in ALLOWED_PURPOSES:
        raise ValueError("expected purpose is not supported")
    if record.purpose != expected_purpose:
        return PolicyDecision(False, "purpose_mismatch")
    if record.revoked:
        return PolicyDecision(False, "revoked")
    if record.used_at is not None:
        return PolicyDecision(False, "already_used")
    if now >= record.expires_at:
        return PolicyDecision(False, "expired")
    return PolicyDecision(True, "accepted", "token accepted")


def mark_token_used(record: TokenRecord, now: datetime) -> TokenRecord:
    if record.used_at is not None:
        raise ValueError("token is already used")
    return replace(record, used_at=now)


if __name__ == "__main__":
    current_time = datetime.now(UTC)
    token = TokenRecord(
        token_id="tok_001",
        subject="learner@example.com",
        purpose="password_reset",
        expires_at=current_time + timedelta(minutes=15),
    )
    decision = validate_token_policy(token, "password_reset", current_time)
    print(decision.public_message)
    print(mark_token_used(token, current_time).used_at is not None)
