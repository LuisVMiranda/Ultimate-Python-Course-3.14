from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import shutil

MONEY_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class LedgerEvent:
    event_id: str
    account: str
    amount: Decimal
    reason: str


def parse_amount(raw: object) -> Decimal:
    if not isinstance(raw, str):
        raise ValueError("amount must be text")
    try:
        value = Decimal(raw).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("amount must be decimal text") from exc
    if value == Decimal("0.00"):
        raise ValueError("amount cannot be zero")
    return value


def parse_event(payload: object) -> LedgerEvent:
    if not isinstance(payload, dict):
        raise ValueError("event line must be a JSON object")
    event_id = payload.get("event_id")
    account = payload.get("account")
    reason = payload.get("reason")
    if not isinstance(event_id, str) or not event_id.startswith("EVT-"):
        raise ValueError("event_id must start with EVT-")
    if not isinstance(account, str) or not account.strip():
        raise ValueError("account is required")
    if not isinstance(reason, str) or len(reason.strip()) < 8:
        raise ValueError("reason must explain the event")
    return LedgerEvent(
        event_id=event_id.strip().upper(),
        account=account.strip().upper(),
        amount=parse_amount(payload.get("amount")),
        reason=reason.strip(),
    )


def event_to_json_line(event: LedgerEvent) -> str:
    payload = {
        "event_id": event.event_id,
        "account": event.account,
        "amount": str(event.amount),
        "reason": event.reason,
    }
    return json.dumps(payload, sort_keys=True)


def append_event(path: Path, event: LedgerEvent) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as file:
        file.write(event_to_json_line(event) + "\n")


def load_events(path: Path) -> list[LedgerEvent]:
    events: list[LedgerEvent] = []
    seen: set[str] = set()
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        event = parse_event(json.loads(line))
        if event.event_id in seen:
            raise ValueError(f"line {line_number}: duplicate event ID {event.event_id}")
        seen.add(event.event_id)
        events.append(event)
    return events


def replay_balances(events: list[LedgerEvent]) -> dict[str, str]:
    balances: dict[str, Decimal] = {}
    for event in events:
        balances[event.account] = balances.get(event.account, Decimal("0.00")) + event.amount
    return {account: str(balance.quantize(MONEY_PLACES)) for account, balance in sorted(balances.items())}


workspace = Path(".verification-temp") / "jsonl-replay-demo"
if workspace.exists():
    shutil.rmtree(workspace)
log_path = workspace / "ledger-events.jsonl"

append_event(log_path, parse_event({"event_id": "EVT-0001", "account": "cash", "amount": "120.00", "reason": "fictional sale"}))
append_event(log_path, parse_event({"event_id": "EVT-0002", "account": "cash", "amount": "-12.00", "reason": "fictional fee"}))

print(log_path.read_text(encoding="utf-8"))
print(replay_balances(load_events(log_path)))