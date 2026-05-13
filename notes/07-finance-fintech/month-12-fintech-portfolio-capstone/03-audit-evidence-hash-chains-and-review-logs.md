# Audit Evidence, Hash Chains, and Review Logs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Create local audit events for important capstone actions.
- Link events with SHA-256 hashes to make changes easier to detect.
- Explain the difference between tamper-evident evidence and tamper-proof storage.
- Avoid leaking sensitive financial details into logs.

## 🧠 Layman Explanation

An audit log is like a careful notebook. It records what happened, when it happened, and what summary was affected.

A hash chain adds page numbers and fingerprints to that notebook. If someone changes an old page, the fingerprints after it stop matching. That does not make the notebook impossible to alter, but it makes alteration easier to notice.

> Key mental model: audit evidence helps reviewers ask, "Did this sequence still match what we recorded?"

## 🌍 Why This Matters

In finance and fintech work, records need traceability. A report is more useful when the project can show which file was imported, how many rows were reviewed, what findings were produced, and which warnings were raised.

| Audit Concern | Capstone Response |
|---|---|
| Hidden edits | Link events with previous hashes |
| Sensitive logs | Store counts and statuses, not raw private notes |
| Unclear sequence | Include deterministic timestamps in fixtures |
| Overclaiming | Label events as educational evidence |
| Reviewability | Use canonical JSON for stable hashing |

This lesson uses local JSON-like events only. It does not teach blockchain, legal evidence handling, production log security, or compliance certification.

## 📚 Concept Walkthrough

| Term | Meaning | Practical Use |
|---|---|---|
| Audit event | One recorded action | Import completed, report generated |
| Canonical JSON | Stable text representation | Same event data hashes the same way |
| Previous hash | Link to earlier event | Creates a chain order |
| Event hash | Fingerprint of current event | Detects accidental or intentional edits |
| Safe payload | Minimized metadata | Avoids storing raw accounts or notes |

The payload should answer review questions without becoming a new privacy problem.

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass


GENESIS_HASH = "0" * 64


@dataclass(frozen=True)
class AuditEvent:
    sequence: int
    timestamp: str
    action: str
    safe_payload: dict[str, object]
    previous_hash: str
    event_hash: str


def canonical_json(data: dict[str, object]) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def hash_event_body(body: dict[str, object]) -> str:
    return hashlib.sha256(canonical_json(body).encode("utf-8")).hexdigest()


def create_event(
    sequence: int,
    timestamp: str,
    action: str,
    safe_payload: dict[str, object],
    previous_hash: str,
) -> AuditEvent:
    body = {
        "sequence": sequence,
        "timestamp": timestamp,
        "action": action,
        "safe_payload": safe_payload,
        "previous_hash": previous_hash,
    }
    return AuditEvent(
        sequence=sequence,
        timestamp=timestamp,
        action=action,
        safe_payload=safe_payload,
        previous_hash=previous_hash,
        event_hash=hash_event_body(body),
    )


def validate_chain(events: list[AuditEvent]) -> list[str]:
    warnings: list[str] = []
    expected_previous = GENESIS_HASH

    for expected_sequence, event in enumerate(events, start=1):
        body = {
            "sequence": event.sequence,
            "timestamp": event.timestamp,
            "action": event.action,
            "safe_payload": event.safe_payload,
            "previous_hash": event.previous_hash,
        }
        if event.sequence != expected_sequence:
            warnings.append(f"sequence_gap:{event.sequence}")
        if event.previous_hash != expected_previous:
            warnings.append(f"previous_hash_mismatch:{event.sequence}")
        if event.event_hash != hash_event_body(body):
            warnings.append(f"event_hash_mismatch:{event.sequence}")
        expected_previous = event.event_hash

    return warnings


if __name__ == "__main__":
    first = create_event(
        sequence=1,
        timestamp="2026-05-05T12:00:00Z",
        action="import_ledger",
        safe_payload={"row_count": 3, "source_name": "fictional_ledger.csv"},
        previous_hash=GENESIS_HASH,
    )
    second = create_event(
        sequence=2,
        timestamp="2026-05-05T12:01:00Z",
        action="write_report",
        safe_payload={"finding_count": 2, "report_name": "summary.json"},
        previous_hash=first.event_hash,
    )
    print([asdict(event) for event in [first, second]])
    print(validate_chain([first, second]))
```

The payload stores counts and file names, not raw account identifiers, private notes, customer names, or full transaction descriptions.

## ⚠️ Common Mistakes

- Logging sensitive records because "it is only a debug file."
- Claiming a hash chain prevents all tampering.
- Hashing pretty-printed JSON sometimes and compact JSON other times.
- Forgetting to validate the chain after reading it back.
- Using the system clock in tests when a fixed timestamp would be repeatable.

## 💡 Reminder

Audit logs should reduce uncertainty without creating a second copy of sensitive financial data.

## 🧼 Clean-Code Lens

- Keep hash input canonical and deterministic.
- Store minimized payloads with counts, statuses, and safe names.
- Validate sequence, previous hash, and event hash separately.
- Use fixed timestamps in tests.
- Explain audit limits in reports and documentation.

## 🧪 Practice Tasks

1. Add an `actor` field with a fictional value such as `"local-user"`.
2. Add a validation warning when an unknown action appears.
3. Write a test that modifies one payload value and expects a hash mismatch.
4. Write a safe payload for a reconciliation run with three findings.
5. Explain why storing raw private notes in an audit log is risky.

## ✅ Knowledge Check

1. What problem does canonical JSON solve?
2. What does `previous_hash` connect?
3. Why is the hash chain tamper-evident instead of tamper-proof?
4. What kinds of values belong in `safe_payload`?
5. Why should tests use fixed timestamps?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: stable serialization, repeatable hashes, sorted keys
END

QUESTION 2
BEGIN
  LINK: current event, earlier event, ordered chain
END

QUESTION 3
BEGIN
  CONSIDER: detection, not prevention, local file limits
END

QUESTION 4
BEGIN
  USE: counts, statuses, safe filenames
  AVOID: raw identifiers, private notes
END

QUESTION 5
BEGIN
  CONSIDER: deterministic tests, no clock flake, repeatable evidence
END
```

## 🔗 Resources

- [Python 3.14 `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Hash chains can make local audit-event changes easier to detect.
- Audit payloads should be minimized and privacy-aware.
- Tamper-evident evidence is useful, but it is not legal or compliance proof.
