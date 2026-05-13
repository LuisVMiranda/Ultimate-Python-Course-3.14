# Ledger Invariants and Reconciliation Edge Cases

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Identify invariants in ledger and reconciliation code.
- Test duplicate IDs, missing matches, amount mismatches, and sign errors.
- Write focused tests for financial edge cases.
- Explain why reconciliation tests should preserve traceability.

## 🧠 Layman Explanation

A ledger test is like checking that every page of a notebook follows the same rules. If a transaction ID appears twice, if a refund has the wrong sign, or if a bank statement line cannot be matched, the notebook may still be readable but no longer trustworthy.

Invariants are the rules that should not break.

> Key mental model: an invariant is a promise the system must keep even when the data is inconvenient.

## 🌍 Why This Matters

Reconciliation work compares two views of financial reality: what your internal ledger says and what an outside statement says. Tests must cover ordinary matches and uncomfortable cases.

| Edge Case | Why It Matters |
|---|---|
| Duplicate transaction ID | May double-count or hide a repeated import |
| Missing statement line | Internal record may not have cleared |
| Missing ledger entry | External activity may need review |
| Amount mismatch | Sign, fee, or correction may be wrong |
| Date mismatch | Timing differences may need clear handling |

The examples here use fictional local records only. A test can flag a review need, but it cannot decide legal liability, account ownership, or regulated reporting requirements.

## 📚 Concept Walkthrough

| Invariant | Plain Meaning | Test Shape |
|---|---|---|
| Unique IDs | One ID means one event | Duplicate IDs raise an error |
| Balanced total | Expected totals agree | Sum equals known `Decimal` value |
| Traceable mismatch | Differences identify source rows | Result includes IDs and reasons |
| Stable ordering | Reports are repeatable | Sort by predictable keys |
| No silent dropping | Unknown rows are reported | Missing match appears in output |

Testing invariants often means checking both the count and the reason. A reconciliation tool that says "3 problems" is less useful than one that names which records need review.

## 💻 Code Example

The matcher below is intentionally small. It matches fictional ledger and statement rows by reference and amount.

```python
from __future__ import annotations

import unittest
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class LedgerRow:
    reference: str
    amount: Decimal


@dataclass(frozen=True)
class StatementRow:
    reference: str
    amount: Decimal


@dataclass(frozen=True)
class ReconciliationFinding:
    reference: str
    status: str
    detail: str


def reject_duplicate_references(rows: list[LedgerRow | StatementRow]) -> None:
    seen: set[str] = set()
    for row in rows:
        if row.reference in seen:
            raise ValueError(f"Duplicate reference: {row.reference}")
        seen.add(row.reference)


def reconcile(
    ledger_rows: list[LedgerRow],
    statement_rows: list[StatementRow],
) -> list[ReconciliationFinding]:
    reject_duplicate_references(ledger_rows)
    reject_duplicate_references(statement_rows)

    statement_by_reference = {row.reference: row for row in statement_rows}
    ledger_by_reference = {row.reference: row for row in ledger_rows}
    findings: list[ReconciliationFinding] = []

    for ledger in ledger_rows:
        statement = statement_by_reference.get(ledger.reference)
        if statement is None:
            findings.append(
                ReconciliationFinding(ledger.reference, "missing_statement", "No statement row")
            )
        elif ledger.amount != statement.amount:
            findings.append(
                ReconciliationFinding(
                    ledger.reference,
                    "amount_mismatch",
                    f"ledger={ledger.amount} statement={statement.amount}",
                )
            )

    for statement in statement_rows:
        if statement.reference not in ledger_by_reference:
            findings.append(
                ReconciliationFinding(statement.reference, "missing_ledger", "No ledger row")
            )

    return sorted(findings, key=lambda finding: (finding.status, finding.reference))


class ReconciliationEdgeCaseTests(unittest.TestCase):
    def test_matching_rows_create_no_findings(self) -> None:
        ledger = [LedgerRow("rent-2026-05", Decimal("-1200.00"))]
        statement = [StatementRow("rent-2026-05", Decimal("-1200.00"))]

        self.assertEqual(reconcile(ledger, statement), [])

    def test_amount_mismatch_is_reported_with_reference(self) -> None:
        ledger = [LedgerRow("fee-001", Decimal("-9.99"))]
        statement = [StatementRow("fee-001", Decimal("-10.99"))]

        findings = reconcile(ledger, statement)

        self.assertEqual(findings[0].reference, "fee-001")
        self.assertEqual(findings[0].status, "amount_mismatch")

    def test_duplicate_references_are_rejected(self) -> None:
        ledger = [
            LedgerRow("dupe-001", Decimal("-5.00")),
            LedgerRow("dupe-001", Decimal("-5.00")),
        ]

        with self.assertRaises(ValueError):
            reconcile(ledger, [])

    def test_missing_rows_are_reported_on_both_sides(self) -> None:
        ledger = [LedgerRow("ledger-only", Decimal("-8.00"))]
        statement = [StatementRow("statement-only", Decimal("-4.00"))]

        statuses = {finding.status for finding in reconcile(ledger, statement)}

        self.assertEqual(statuses, {"missing_statement", "missing_ledger"})


if __name__ == "__main__":
    unittest.main()
```

Notice that each test protects a different invariant. This is easier to debug than one large test that checks everything at once.

## ⚠️ Common Mistakes

- Treating reconciliation mismatches as program crashes instead of review findings.
- Allowing duplicate references to overwrite earlier rows in a dictionary.
- Testing only equal amounts and never testing one-cent differences.
- Returning findings in unpredictable order, which makes reports and tests flaky.
- Including raw customer names or real account numbers in test fixtures.

## 💡 Reminder

Every mismatch should be traceable enough for review, but test fixtures should still be fictional and privacy-safe.

## 🧼 Clean-Code Lens

- Validate uniqueness before building dictionaries.
- Return structured findings instead of plain strings.
- Sort findings with stable keys.
- Keep reconciliation matching separate from CSV parsing.
- Write one test per important edge case when possible.

## 🧪 Practice Tasks

1. Add a test for a one-cent amount mismatch.
2. Add a `date` field and decide whether same-reference date differences should be warnings.
3. Add a test that verifies findings are sorted by status and reference.
4. Add a duplicate statement reference test.

## ✅ Knowledge Check

1. What is a ledger invariant?
2. Why can duplicate references be dangerous before building a dictionary?
3. Why should reconciliation findings include references or IDs?
4. What is the difference between a missing ledger row and a missing statement row?
5. Why is stable ordering useful in financial tests?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: rule, always true, balance, uniqueness, traceability
END

QUESTION 2
BEGIN
  CONSIDER: overwrite risk, silent data loss, double-counting
END

QUESTION 3
BEGIN
  CONSIDER: review workflow, traceability, debugging, audit trail
END

QUESTION 4
BEGIN
  CONSIDER: internal source, external source, unmatched side
END

QUESTION 5
BEGIN
  CONSIDER: deterministic reports, repeatable assertions, less flakiness
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Financial edge cases deserve named tests because they are where quiet errors hide.
- Reconciliation tests should check status, reference, and reason.
- Stable ordering and structured findings make failures easier to review.
