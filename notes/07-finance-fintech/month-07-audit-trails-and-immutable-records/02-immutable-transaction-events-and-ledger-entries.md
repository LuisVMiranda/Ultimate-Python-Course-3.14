# 02 - Immutable Transaction Events And Ledger Entries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Model transaction and correction events as immutable records.
- Validate signs, accounts, references, and correction targets.
- Explain how event records differ from current balances.
- Use `Decimal` and `dataclass` together for finance-like data.
- Build a small replay function that turns events into balances.

## 🧠 Layman Explanation

A ledger event is like a stamped form. Once the form is accepted, you do not change the ink. If a number was wrong, you stamp a new form that points to the old one and explains the fix.

> Key mental model: records describe history; replay turns history into the current answer.

The event list in this lesson is fictional. It teaches software structure, not bookkeeping advice, accounting policy, or legal retention rules.

## 🌍 Why This Matters

Professional systems often store historical records separately from current summaries. A current balance is convenient, but it is only trustworthy when the team can rebuild it from source events.

| Design Choice | Why It Helps |
|---|---|
| Frozen event dataclass | Prevents accidental in-memory mutation |
| Explicit event kind | Keeps transaction and correction logic readable |
| Correction target ID | Makes review trail navigable |
| Replay function | Rebuilds balances from source history |
| Validation before replay | Stops bad records early |

## 📚 Concept Walkthrough

The basic pattern is:

| Step | Question | Example |
|---|---|---|
| Validate | Is this event shaped correctly? | Amount is nonzero `Decimal` |
| Store | Can we keep it without editing? | Frozen event record |
| Replay | What does history mean now? | Sum active amounts by account |
| Correct | How do we fix a prior event? | Append a reversing correction |

Corrections in this lesson carry their own amount. A later capstone will also track status and hash-chain evidence.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Treating balance rows as history | Summaries lose detail | Keep source events |
| Allowing duplicate IDs | Replay becomes ambiguous | Reject duplicates |
| Letting corrections float without targets | Reviewers cannot trace the fix | Require target IDs |
| Using positive-only amounts | Expenses and reversals become awkward | Validate signed amounts intentionally |
| Mutating events during replay | History changes while reading | Return new summaries |

## 💡 Reminder

Do not confuse "the record of what happened" with "the balance we calculate from it."

## 🧼 Clean-Code Lens

- Keep event construction separate from replay.
- Reject ambiguous IDs before calculation.
- Use signed `Decimal` values intentionally.
- Treat correction target fields as required review links.
- Return a new balance dictionary instead of modifying event objects.

## 🧪 Practice Tasks

1. Add validation that account names must match an allowlist.
2. Add a rejected correction that targets a missing event.
3. Add a balance for a `CARD` account.
4. Explain why the replay function sorts output accounts.
5. Add a test-style example for duplicate event IDs.

## ✅ Knowledge Check

1. What is the difference between an event and a balance?
2. Why does the code reject duplicate event IDs?
3. Why must a correction point to another event?
4. Why can transaction amounts be negative?
5. What does `frozen=True` help prevent?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: source history, calculated summary, duplicate ambiguity
  WATCH: correction target, signed amount, accidental mutation
END

PRACTICE
BEGIN
  ADD: account allowlist, missing-target check, duplicate-ID scenario
  EXPLAIN: stable output order, replay from immutable events
END
```

## 🔗 Resources

- [Official Python `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Official Python `re` documentation](https://docs.python.org/3.14/library/re.html)
- [NIST SP 800-92: Guide to Computer Security Log Management](https://www.nist.gov/publications/guide-computer-security-log-management)

## 🧭 Takeaways

- Immutable events preserve historical intent.
- Balances should be rebuilt from events, not treated as source truth.
- Corrections need traceable targets and clear descriptions.
