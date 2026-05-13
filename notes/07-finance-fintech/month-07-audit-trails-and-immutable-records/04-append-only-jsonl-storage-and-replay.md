# 04 - Append-Only JSONL Storage And Replay

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why append-only JSONL is useful for small audit exercises.
- Write one validated event per line.
- Read and validate fictional events before replay.
- Rebuild balances from an event log.
- Avoid common filesystem and privacy mistakes.

## 🧠 Layman Explanation

JSONL is a stack of small paper slips. Each line is one record. Appending means adding a new slip to the bottom instead of rewriting the whole stack.

> Key mental model: an append-only event log is useful because current state can be rebuilt from a readable sequence of facts.

This is an educational local-file pattern. It is not a database, not a backup system, not a fraud-prevention system, and not a legal record-retention solution.

## 🌍 Why This Matters

Small finance tools often start with files. A careful JSONL log can teach habits that later transfer to databases and message systems: validate input, append corrections, replay deterministically, and minimize reports.

| Concern | File-Based Habit |
|---|---|
| Traceability | Keep one event per line |
| Recovery | Replay events into state |
| Privacy | Do not include unnecessary private fields |
| Safety | Write only inside expected workspace paths |
| Performance | Stream lines instead of loading huge files blindly |

## 📚 Concept Walkthrough

JSONL replay has four responsibilities:

| Responsibility | Function |
|---|---|
| Convert event to JSON | `event_to_json_line` |
| Append safely | `append_event` |
| Parse each line | `load_events` |
| Rebuild balances | `replay_balances` |

The example writes to a workspace-local `.verification-temp` folder so it stays easy to inspect and delete.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Rewriting the whole log for every correction | Mistakes can erase history | Append a new event |
| Loading unvalidated records into balances | Bad data becomes trusted | Parse each line first |
| Storing raw customer notes | Privacy exposure | Store minimal reason text |
| Writing outside the project folder | Accidental file damage | Use explicit workspace paths |
| Assuming JSONL solves concurrency | Multiple writers can interleave | Use a database or lock strategy for real systems |

## 💡 Reminder

Append-only is a discipline in how you write records; the filesystem will not enforce professional policy for you.

## 🧼 Clean-Code Lens

- Keep serialization and parsing symmetrical.
- Validate each line before replay.
- Use stable IDs and duplicate checks.
- Write one event per line for easier inspection.
- Keep examples bounded and local.

## 🧪 Practice Tasks

1. Add an `occurred_on` field and validate it with `date.fromisoformat`.
2. Add a rejected fixture with a blank reason.
3. Add a replay summary that counts events per account.
4. Explain why the example uses `.verification-temp`.
5. Write a note about when JSONL should be replaced by a database.

## ✅ Knowledge Check

1. What does JSONL mean in plain language?
2. Why is one event per line useful for audit exercises?
3. Why does the loader check for duplicate event IDs?
4. What privacy risk can a free-text reason create?
5. Why is append-only JSONL not enough for concurrent production writers?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: line-per-record, replay, duplicate IDs
  WATCH: private reason text, filesystem limits, concurrent writes
END

PRACTICE
BEGIN
  ADD: occurred_on parse, blank-reason rejection, event counts
  DOCUMENT: local temp folder, database threshold
END
```

## 🔗 Resources

- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [NIST SP 800-92: Guide to Computer Security Log Management](https://www.nist.gov/publications/guide-computer-security-log-management)

## 🧭 Takeaways

- JSONL is a practical teaching format for append-only records.
- Replay turns event history into current balances.
- File-based audit exercises still need validation, privacy, and clear production limits.
