# 05 - Audit Reports, Privacy, And Tests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a minimized audit report from fictional ledger events.
- Mask owner and account-like fields.
- Test balance replay, privacy filtering, and tamper warnings.
- Explain why deterministic fixtures matter for finance tests.
- Keep report wording within educational, non-advisory limits.

## 🧠 Layman Explanation

An audit report is a review folder, not a data dump. It should show enough to explain the work, but not so much that it exposes private details unnecessarily.

> Key mental model: a good audit report answers the review question while leaving sensitive source data behind.

This lesson uses fictional events only. It does not create a compliance report, external audit opinion, accounting certification, tax statement, or regulated customer disclosure.

## 🌍 Why This Matters

Finance teams often need review artifacts for managers, analysts, engineers, or support teams. The safer report is usually the smaller report: balances, counts, warnings, and methodology, not raw notes, private identifiers, or full source payloads.

| Report Field | Keep? | Reason |
|---|---|---|
| Masked owner | Sometimes | Helps identify fixture without exposing full name |
| Account balances | Yes | Main review output |
| Event count | Yes | Helps spot missing records |
| Raw descriptions | Usually no | Can expose private behavior |
| Chain warnings | Yes | Highlights integrity concerns |

## 📚 Concept Walkthrough

The test plan should cover behavior, not only happy-path output.

| Test Area | Example Assertion |
|---|---|
| Replay correctness | Balance equals expected amount |
| Privacy minimization | Raw owner does not appear in report text |
| Warning behavior | Broken chain appears in warnings |
| Validation | Duplicate IDs fail |
| Limits | Report includes educational disclaimer |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
import json
import unittest

MONEY_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class AuditEvent:
    event_id: str
    account: str
    amount: Decimal
    previous_hash_ok: bool


def replay_balances(events: list[AuditEvent]) -> dict[str, str]:
    balances: dict[str, Decimal] = {}
    seen: set[str] = set()
    for event in events:
        if event.event_id in seen:
            raise ValueError(f"duplicate event ID: {event.event_id}")
        seen.add(event.event_id)
        balances[event.account] = balances.get(event.account, Decimal("0.00")) + event.amount
    return {account: str(balance.quantize(MONEY_PLACES)) for account, balance in sorted(balances.items())}


def mask_owner(owner: str) -> str:
    clean = owner.strip()
    if len(clean) < 2:
        return "redacted"
    return f"{clean[0]}***{clean[-1]}"


def build_audit_report(owner: str, events: list[AuditEvent]) -> dict[str, object]:
    warnings = [
        f"{event.event_id}: previous hash check failed"
        for event in events
        if not event.previous_hash_ok
    ]
    return {
        "metadata": {
            "owner": mask_owner(owner),
            "purpose": "educational fictional audit review",
            "limitations": "not legal, tax, banking, accounting, or compliance advice",
        },
        "summary": {
            "event_count": len(events),
            "balances": replay_balances(events),
            "warnings": warnings,
        },
    }


class AuditReportTests(unittest.TestCase):
    def test_report_masks_owner_and_keeps_balances(self) -> None:
        events = [
            AuditEvent("EVT-0001", "CASH", Decimal("100.00"), True),
            AuditEvent("EVT-0002", "CASH", Decimal("-25.00"), True),
        ]

        report = build_audit_report("Riley Stone", events)
        report_text = json.dumps(report)

        self.assertEqual(report["metadata"]["owner"], "R***e")
        self.assertEqual(report["summary"]["balances"]["CASH"], "75.00")
        self.assertNotIn("Riley Stone", report_text)
        self.assertIn("not legal", report["metadata"]["limitations"])

    def test_broken_hash_warning_is_visible(self) -> None:
        report = build_audit_report("Ava", [AuditEvent("EVT-0009", "CASH", Decimal("1.00"), False)])

        self.assertEqual(report["summary"]["warnings"], ["EVT-0009: previous hash check failed"])

    def test_duplicate_ids_fail_before_report(self) -> None:
        events = [
            AuditEvent("EVT-0001", "CASH", Decimal("10.00"), True),
            AuditEvent("EVT-0001", "CARD", Decimal("-10.00"), True),
        ]

        with self.assertRaises(ValueError):
            build_audit_report("Riley Stone", events)


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Reporting raw owner names | Unnecessary privacy exposure | Mask or omit |
| Testing only final JSON shape | Bugs in calculations can pass | Assert balances and warnings |
| Hiding integrity warnings | Reviewers miss risk signals | Surface warnings clearly |
| Using random live data | Tests become unstable and risky | Use deterministic fictional fixtures |
| Writing advice-like conclusions | Oversteps the tool | Use educational review language |

## 💡 Reminder

Audit reports should be small enough to share safely and specific enough to review meaningfully.

## 🧼 Clean-Code Lens

- Build reports from whitelisted fields.
- Keep calculations testable without filesystem access.
- Test privacy behavior directly.
- Treat warnings as report data, not console noise.
- Include limitations in generated metadata.

## 🧪 Practice Tasks

1. Add an `account_count` field to the summary.
2. Add a test that confirms raw event descriptions are not included.
3. Add a warning count beside the warnings list.
4. Explain why tests should not depend on live account exports.
5. Write a stricter masking rule for one-character owner names.

## ✅ Knowledge Check

1. Why should an audit report not include every source field?
2. Which test proves owner privacy is protected?
3. Why should broken hash checks be included in report data?
4. What makes a deterministic fixture useful?
5. Why does the report include limitation text?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: minimization, masked owner, warning visibility
  WATCH: deterministic fixtures, no-advice and no-compliance limits
END

PRACTICE
BEGIN
  ADD: account count, warning count, privacy assertion
  DOCUMENT: no live exports, stricter mask behavior
END
```

## 🔗 Resources

- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [NIST SP 800-92: Guide to Computer Security Log Management](https://www.nist.gov/publications/guide-computer-security-log-management)

## 🧭 Takeaways

- Audit reports should explain without oversharing.
- Privacy behavior deserves direct tests.
- Deterministic fictional fixtures make finance examples safer and easier to trust.
