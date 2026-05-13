# Finance Test Suite Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local `unittest` suite for fictional finance calculations.
- Test money totals, duplicate detection, reconciliation mismatches, and minimized reports.
- Use deterministic fixtures without live services or real financial records.
- Explain what a passing test suite does and does not prove.

## 🧠 Layman Explanation

This capstone is a quality checkpoint for a small finance tool. The code does not try to be a bank, broker, tax product, or compliance system. It gives learners a practical test suite that checks whether a few financial rules still work.

The capstone should feel like a professional habit: before trusting a report, run the tests that protect the report.

> Key mental model: a finance test suite is a repeatable review checklist that Python can execute.

## 🌍 Why This Matters

Employers value developers who can do more than write calculations. They need people who can prove calculations still behave correctly after changes.

This capstone ties together the month:

| Area | Protected Behavior |
|---|---|
| Money values | `Decimal` totals and cent rounding |
| Ledger validation | Duplicate transaction IDs are rejected |
| Reconciliation | Missing and mismatched records are reported |
| Privacy | Raw private fields do not appear in reports |
| Determinism | Tests use local fictional fixtures only |

Passing tests do not make the tool regulated, legally compliant, investment-safe, tax-safe, or production-ready. They provide engineering evidence for a bounded educational tool.

## 📚 Concept Walkthrough

| Component | Responsibility | Test Focus |
|---|---|---|
| `Transaction` | Holds one fictional row | Required fields and amounts |
| `validate_unique_ids()` | Protects duplicate invariant | Raises on repeated IDs |
| `calculate_total()` | Adds money values | Exact `Decimal` result |
| `reconcile()` | Compares ledger and statement | Review findings |
| `build_report()` | Produces minimized output | No account labels or private notes |

The suite is intentionally small enough for a beginner to understand, but structured enough to model professional boundaries.

## 💻 Code Example

Save this as a standalone file such as `test_finance_suite.py` and run it with `python -m unittest test_finance_suite.py`. It uses only fictional local data.

```python
from __future__ import annotations

import unittest
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP


CENTS = Decimal("0.01")


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    account_label: str
    reference: str
    category: str
    amount: Decimal
    private_note: str


@dataclass(frozen=True)
class StatementLine:
    reference: str
    amount: Decimal


@dataclass(frozen=True)
class Finding:
    reference: str
    status: str


def to_money(raw_value: str) -> Decimal:
    return Decimal(raw_value).quantize(CENTS, rounding=ROUND_HALF_UP)


def validate_unique_ids(transactions: list[Transaction]) -> None:
    seen: set[str] = set()
    for transaction in transactions:
        if transaction.transaction_id in seen:
            raise ValueError(f"Duplicate transaction ID: {transaction.transaction_id}")
        seen.add(transaction.transaction_id)


def calculate_total(transactions: list[Transaction]) -> Decimal:
    return sum((transaction.amount for transaction in transactions), Decimal("0.00")).quantize(CENTS)


def reconcile(
    transactions: list[Transaction],
    statement_lines: list[StatementLine],
) -> list[Finding]:
    statement_by_reference = {line.reference: line for line in statement_lines}
    transaction_by_reference = {transaction.reference: transaction for transaction in transactions}
    findings: list[Finding] = []

    for transaction in transactions:
        line = statement_by_reference.get(transaction.reference)
        if line is None:
            findings.append(Finding(transaction.reference, "missing_statement"))
        elif transaction.amount != line.amount:
            findings.append(Finding(transaction.reference, "amount_mismatch"))

    for line in statement_lines:
        if line.reference not in transaction_by_reference:
            findings.append(Finding(line.reference, "missing_ledger"))

    return sorted(findings, key=lambda finding: (finding.status, finding.reference))


def build_report(transactions: list[Transaction], findings: list[Finding]) -> dict[str, object]:
    return {
        "schema_version": 1,
        "transaction_count": len(transactions),
        "total": str(calculate_total(transactions)),
        "finding_count": len(findings),
        "finding_statuses": sorted({finding.status for finding in findings}),
        "privacy_note": "Account labels and private notes are excluded.",
    }


class FinanceTestSuiteCapstone(unittest.TestCase):
    def fixture_transactions(self) -> list[Transaction]:
        return [
            Transaction("tx-001", "acct-demo-a", "rent-2026-05", "housing", to_money("-1200.00"), "demo note"),
            Transaction("tx-002", "acct-demo-a", "pay-2026-05", "income", to_money("2500.00"), "demo note"),
            Transaction("tx-003", "acct-demo-a", "fee-2026-05", "fees", to_money("-2.345"), "rounding demo"),
        ]

    def test_total_uses_decimal_cent_rounding(self) -> None:
        total = calculate_total(self.fixture_transactions())

        self.assertEqual(total, Decimal("1297.65"))

    def test_duplicate_transaction_ids_are_rejected(self) -> None:
        duplicate = Transaction("tx-001", "acct-demo-b", "other", "misc", to_money("-1.00"), "demo")
        transactions = self.fixture_transactions() + [duplicate]

        with self.assertRaises(ValueError):
            validate_unique_ids(transactions)

    def test_reconciliation_reports_missing_and_mismatched_rows(self) -> None:
        statement_lines = [
            StatementLine("rent-2026-05", to_money("-1200.00")),
            StatementLine("pay-2026-05", to_money("2499.00")),
            StatementLine("external-only", to_money("-8.00")),
        ]

        findings = reconcile(self.fixture_transactions(), statement_lines)
        statuses = [finding.status for finding in findings]

        self.assertEqual(statuses, ["amount_mismatch", "missing_ledger", "missing_statement"])

    def test_report_minimizes_private_fields(self) -> None:
        transactions = self.fixture_transactions()
        findings = reconcile(transactions, [])

        report = build_report(transactions, findings)
        report_text = repr(report)

        self.assertEqual(report["schema_version"], 1)
        self.assertNotIn("acct-demo-a", report_text)
        self.assertNotIn("demo note", report_text)


if __name__ == "__main__":
    unittest.main()
```

The fixture intentionally includes `-2.345` so the suite checks the rounding rule. It also creates missing and mismatched reconciliation rows so learners can see review statuses.

## ⚠️ Common Mistakes

- Treating one capstone test as enough coverage for every financial risk.
- Letting report tests pass while leaking account labels or private notes.
- Forgetting to run duplicate-ID validation before report generation.
- Using today's date or a live provider in a capstone that should be repeatable.
- Interpreting a passing educational suite as regulated approval.

## 💡 Reminder

A strong beginner capstone does not test everything. It tests the most important promises clearly and repeatably.

## 🧼 Clean-Code Lens

- Keep fixtures fictional and small.
- Keep calculations pure and reports minimized.
- Test invalid states before testing polished outputs.
- Use explicit status strings for findings.
- Keep failure messages and test names readable enough for code review.

## 🧪 Practice Tasks

1. Add a test that proves `validate_unique_ids()` accepts unique transactions.
2. Add a `currency` field and test that mixed currencies are rejected before totals are calculated.
3. Add a report allowlist test that checks the exact set of report keys.
4. Add a regression test for a one-cent rounding bug.
5. Split the capstone into a module and a separate test file.

## ✅ Knowledge Check

1. What does this capstone test suite prove?
2. What does it not prove?
3. Why does the fixture include an amount with three decimal places?
4. Why should privacy minimization be tested in the capstone?
5. Why are status strings useful in reconciliation findings?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: bounded rules, deterministic evidence, calculations, invariants
END

QUESTION 2
BEGIN
  CONSIDER: no regulation, no advice, no production certification
END

QUESTION 3
BEGIN
  CONSIDER: cent rounding, edge case, expected total
END

QUESTION 4
BEGIN
  CONSIDER: sensitive fields, report leak prevention, privacy habit
END

QUESTION 5
BEGIN
  CONSIDER: readable reports, stable assertions, review workflow
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- A finance test suite should protect calculations, invariants, edge cases, and privacy boundaries.
- Deterministic fictional fixtures make tests safer and easier to explain.
- Passing tests provide bounded engineering confidence, not financial or legal certification.
