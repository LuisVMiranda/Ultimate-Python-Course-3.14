from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
import re

MONEY_PLACES = Decimal("0.01")
EVENT_ID_RE = re.compile(r"^EVT-[0-9]{4}$")


@dataclass(frozen=True)
class AuditEvent:
    event_id: str
    occurred_on: date
    event_type: str
    account: str
    amount: Decimal
    reason: str


def parse_money(raw: str, field: str) -> Decimal:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError(f"{field} must be decimal text")
    if "," in raw or "$" in raw:
        raise ValueError(f"{field} must not include formatting")
    try:
        value = Decimal(raw).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field} must be decimal text") from exc
    if value == Decimal("0.00"):
        raise ValueError(f"{field} cannot be zero")
    return value


def parse_event_id(raw: str) -> str:
    clean = raw.strip().upper()
    if not EVENT_ID_RE.fullmatch(clean):
        raise ValueError("event_id must look like EVT-0001")
    return clean


def build_audit_event(
    event_id: str,
    occurred_on: str,
    event_type: str,
    account: str,
    amount: str,
    reason: str,
) -> AuditEvent:
    clean_type = event_type.strip().lower()
    if clean_type not in {"transaction", "correction"}:
        raise ValueError("event_type must be transaction or correction")
    clean_account = account.strip().upper()
    if clean_account not in {"CASH", "CARD", "SAVINGS"}:
        raise ValueError("account must be CASH, CARD, or SAVINGS")
    clean_reason = reason.strip()
    if len(clean_reason) < 8:
        raise ValueError("reason must explain the business purpose")
    return AuditEvent(
        event_id=parse_event_id(event_id),
        occurred_on=date.fromisoformat(occurred_on),
        event_type=clean_type,
        account=clean_account,
        amount=parse_money(amount, "amount"),
        reason=clean_reason,
    )


event = build_audit_event(
    "evt-0001",
    "2026-05-05",
    "transaction",
    "cash",
    "125.40",
    "fictional invoice payment",
)
print(event)