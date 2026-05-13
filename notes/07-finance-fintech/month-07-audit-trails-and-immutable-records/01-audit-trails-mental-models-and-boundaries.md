# 01 - Audit Trails, Mental Models, And Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain an audit trail in plain language.
- Distinguish source events, corrections, snapshots, and reports.
- Explain why professional finance tools append corrections instead of silently editing history.
- Identify privacy and misuse boundaries for audit-like data.
- Model a small fictional audit event with safe Python types.

## 🧠 Layman Explanation

An audit trail is a notebook that shows what happened, when it happened, and why the current answer looks the way it does. If a mistake is found, a careful clerk does not rip out the old page. They add a new note explaining the correction.

> Key mental model: an audit trail is a readable history of changes, not a magic guarantee that every change was honest.

In this course, every audit trail is fictional and local. The examples teach traceability, validation, privacy, and testing. They do not create a regulated accounting system, banking record, tax record, legal archive, or compliance certification.

## 🌍 Why This Matters

Finance and fintech teams need to explain how numbers changed. A balance may be correct today, but a reviewer may still ask: which transaction created it, which correction changed it, who approved the correction, and whether private details were exposed in reports.

| Term | Plain Meaning | Professional Boundary |
|---|---|---|
| Event | Something that happened | Validate before it enters history |
| Correction | A later event that fixes meaning | Do not erase the original event |
| Snapshot | Current view after replay | Can be rebuilt from events |
| Audit report | Review summary | Should minimize private details |
| Tamper evidence | A signal something changed | Not the same as prevention or legal proof |

## 📚 Concept Walkthrough

Audit trails are useful because they separate two questions:

| Question | Example | Python Habit |
|---|---|---|
| What happened? | A fictional deposit was recorded | Immutable event record |
| What is true now? | The active balance is updated | Replay events into state |
| What changed later? | A correction reversed a typo | Append a correction event |
| What can be shown safely? | Mask owner and account-like fields | Whitelist report output |

This lesson starts with a small event model. Later lessons will add hash chains, JSONL storage, replay, tests, and a capstone CLI.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Editing old records silently | Reviewers cannot reconstruct history | Append corrections |
| Calling hashes "proof" | Overstates the guarantee | Say tamper-evident signal |
| Logging raw account details | Reports leak sensitive data | Mask or omit private fields |
| Mixing real statements into exercises | Privacy and consent risk | Use fictional fixtures |
| Accepting vague reasons | Corrections become hard to review | Require useful explanations |

## 💡 Reminder

Auditability starts with boring discipline: validate inputs, name events clearly, and preserve history.

## 🧼 Clean-Code Lens

- Use immutable records for historical events.
- Parse money-like values from strings with `Decimal`.
- Keep allowed event types explicit.
- Make correction reasons meaningful.
- Treat account-like labels as private even in educational examples.

## 🧪 Practice Tasks

1. Add a rejected example for `event_id="123"`.
2. Add a new allowed account called `FEES`.
3. Write a one-paragraph note explaining why corrections are appended.
4. Add a validation rule that rejects future dates.
5. Explain which fields should be omitted from a public audit report.

## ✅ Knowledge Check

1. What is an audit trail in everyday language?
2. Why should a correction usually be appended instead of editing an old event?
3. What does a frozen dataclass protect in this example?
4. Why is a hash chain not the same as legal proof?
5. Which event fields could expose private financial behavior?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: notebook history, append correction, immutable snapshot
  WATCH: tamper evidence limits, account and reason privacy
END

PRACTICE
BEGIN
  ADD: invalid ID case, FEES allowlist, future-date guard
  DOCUMENT: correction event, private fields, no-compliance claim
END
```

## 🔗 Resources

- [Official Python `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [NIST SP 800-92: Guide to Computer Security Log Management](https://www.nist.gov/publications/guide-computer-security-log-management)

## 🧭 Takeaways

- Audit trails explain change history; they do not automatically prove honesty.
- Corrections should usually be new records, not silent edits.
- Financial audit examples need validation, privacy, and careful wording from the start.
