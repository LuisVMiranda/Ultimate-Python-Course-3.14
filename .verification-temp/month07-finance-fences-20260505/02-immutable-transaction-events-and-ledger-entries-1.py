from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re

MONEY_PLACES = Decimal("0.01")
EVENT_ID_RE = re.compile(r"^EVT-[0-9]{4}$")


@dataclass(frozen=True)
class LedgerEvent:
    event_id: str
    kind: str
    account: str
    amount: Decimal
    description: str
    corrects_event_id: str | None = None


def parse_amount(raw: str) -> Decimal:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("amount must be decimal text")
    if "," in raw or "$" in raw:
        raise ValueError("amount must not contain formatting")
    try:
        amount = Decimal(raw).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("amount must be decimal text") from exc
    if amount == Decimal("0.00"):
        raise ValueError("amount cannot be zero")
    return amount


def parse_event_id(raw: str) -> str:
    clean = raw.strip().upper()
    if not EVENT_ID_RE.fullmatch(clean):
        raise ValueError("event IDs must look like EVT-0001")
    return clean


def make_event(
    event_id: str,
    kind: str,
    account: str,
    amount: str,
    description: str,
    corrects_event_id: str | None = None,
) -> LedgerEvent:
    clean_kind = kind.strip().lower()
    if clean_kind not in {"transaction", "correction"}:
        raise ValueError("kind must be transaction or correction")
    clean_description = description.strip()
    if len(clean_description) < 8:
        raise ValueError("description must explain the event")
    target = parse_event_id(corrects_event_id) if corrects_event_id else None
    if clean_kind == "correction" and target is None:
        raise ValueError("correction events must point to an event")
    if clean_kind == "transaction" and target is not None:
        raise ValueError("transaction events should not correct another event")
    return LedgerEvent(
        event_id=parse_event_id(event_id),
        kind=clean_kind,
        account=account.strip().upper(),
        amount=parse_amount(amount),
        description=clean_description,
        corrects_event_id=target,
    )


def replay_balances(events: list[LedgerEvent]) -> dict[str, Decimal]:
    seen: set[str] = set()
    balances: dict[str, Decimal] = {}
    for event in events:
        if event.event_id in seen:
            raise ValueError(f"duplicate event ID: {event.event_id}")
        seen.add(event.event_id)
        balances[event.account] = balances.get(event.account, Decimal("0.00")) + event.amount
    return {account: balance.quantize(MONEY_PLACES) for account, balance in sorted(balances.items())}


events = [
    make_event("EVT-0001", "transaction", "cash", "100.00", "fictional client payment"),
    make_event("EVT-0002", "transaction", "cash", "-15.25", "fictional service fee"),
    make_event("EVT-0003", "correction", "cash", "5.25", "corrects overstated fee", "EVT-0002"),
]
print(replay_balances(events))