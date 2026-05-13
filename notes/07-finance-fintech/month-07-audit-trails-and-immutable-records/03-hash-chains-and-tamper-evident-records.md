# 03 - Hash Chains And Tamper-Evident Records

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain hash chains in beginner-friendly language.
- Serialize records into canonical JSON before hashing.
- Link records with previous hashes.
- Detect changed, removed, or reordered fictional events.
- State the limits of tamper-evident records clearly.

## 🧠 Layman Explanation

A hash is like a short fingerprint for data. If the data changes, the fingerprint changes. A hash chain puts each record's fingerprint into the next record, so changing one page can disturb every page after it.

> Key mental model: a hash chain can reveal that history changed, but it cannot explain who changed it or whether the original history was truthful.

The examples use SHA-256 from Python's standard library. This is useful for learning tamper evidence, but it is not a replacement for access control, backups, digital signatures, legal retention systems, or regulated compliance processes.

## 🌍 Why This Matters

Fintech teams may need to notice when records drift between a source file, a report, and a review artifact. Hash chains help with detection because the chain depends on record order and content.

| Change | What A Hash Chain Can Show | What It Cannot Show Alone |
|---|---|---|
| Edited amount | Current hash differs | Who edited it |
| Removed event | Next previous-hash check fails | Why it was removed |
| Reordered events | Previous hashes no longer match | Original business intent |
| Fake new chain | Internal checks may pass | External trust without anchoring |

## 📚 Concept Walkthrough

Reliable hashing needs stable input. Python dictionaries preserve insertion order, but audit records should still use canonical JSON so different code paths produce the same text for the same data.

| Habit | Purpose |
|---|---|
| `sort_keys=True` | Stable key order |
| `separators=(",", ":")` | No whitespace surprises |
| UTF-8 encoding | Predictable bytes |
| Previous hash field | Links record order |
| Verification loop | Detects broken links |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass, asdict
from decimal import Decimal
import hashlib
import json

GENESIS_HASH = "0" * 64


@dataclass(frozen=True)
class ChainRecord:
    event_id: str
    account: str
    amount: Decimal
    previous_hash: str


def canonical_payload(record: ChainRecord) -> dict[str, str]:
    return {
        "account": record.account,
        "amount": str(record.amount),
        "event_id": record.event_id,
        "previous_hash": record.previous_hash,
    }


def canonical_json(payload: dict[str, str]) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"))


def record_hash(record: ChainRecord) -> str:
    data = canonical_json(canonical_payload(record)).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def append_record(records: list[ChainRecord], event_id: str, account: str, amount: str) -> ChainRecord:
    previous = record_hash(records[-1]) if records else GENESIS_HASH
    return ChainRecord(
        event_id=event_id,
        account=account.strip().upper(),
        amount=Decimal(amount).quantize(Decimal("0.01")),
        previous_hash=previous,
    )


def verify_chain(records: list[ChainRecord]) -> list[str]:
    problems: list[str] = []
    expected_previous = GENESIS_HASH
    seen: set[str] = set()
    for index, record in enumerate(records, start=1):
        if record.event_id in seen:
            problems.append(f"record {index}: duplicate event ID {record.event_id}")
        if record.previous_hash != expected_previous:
            problems.append(f"record {index}: previous hash mismatch")
        seen.add(record.event_id)
        expected_previous = record_hash(record)
    return problems


records: list[ChainRecord] = []
records.append(append_record(records, "EVT-0001", "cash", "100.00"))
records.append(append_record(records, "EVT-0002", "cash", "-20.00"))

print(asdict(records[1]))
print(verify_chain(records))
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Hashing pretty JSON sometimes and compact JSON other times | Same data gets different hashes | Canonicalize before hashing |
| Using MD5 or SHA-1 for security claims | Collision weaknesses are known | Use SHA-256 for this lesson |
| Claiming tamper-proof storage | Hashes do not prevent edits | Say tamper-evident |
| Omitting previous hash | Records are not linked | Include prior digest |
| Verifying only the last record | Earlier changes may be missed | Walk the whole chain |

## 💡 Reminder

A hash chain is an alarm wire, not a vault door.

## 🧼 Clean-Code Lens

- Keep canonical serialization in one function.
- Hash bytes, not Python objects directly.
- Store `Decimal` values as strings in canonical payloads.
- Verify duplicate IDs and previous hashes together.
- Write limitation language beside any tamper-evidence report.

## 🧪 Practice Tasks

1. Change the amount of the first record after the second record is created and observe verification.
2. Add a `created_at` field and include it in the canonical payload.
3. Add a rejected example for duplicate event IDs.
4. Explain why `sort_keys=True` matters.
5. Write a short limitation note for a report that uses hashes.

## ✅ Knowledge Check

1. What is a hash in plain language?
2. Why does a hash chain include the previous record's hash?
3. Why does the example use canonical JSON?
4. What can a tamper-evident chain fail to prove?
5. Why should reports avoid the phrase "tamper-proof"?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: fingerprint, previous digest, stable JSON bytes
  WATCH: identity, intent, legal proof, prevention language
END

PRACTICE
BEGIN
  MODIFY: first amount, include timestamp, duplicate ID
  DOCUMENT: canonical ordering, tamper-evident limits
END
```

## 🔗 Resources

- [Official Python `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [NIST SP 800-92: Guide to Computer Security Log Management](https://www.nist.gov/publications/guide-computer-security-log-management)

## 🧭 Takeaways

- Hash chains make unexpected changes easier to detect.
- Stable serialization is part of correctness.
- Tamper-evident does not mean tamper-proof, authorized, complete, or legally sufficient.
