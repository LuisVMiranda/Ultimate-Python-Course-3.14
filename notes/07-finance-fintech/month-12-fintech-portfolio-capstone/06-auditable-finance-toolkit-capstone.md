# Auditable Finance Toolkit Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine money parsing, reconciliation, audit evidence, reporting, and tests into one capstone.
- Build a local standard-library-only toolkit for fictional finance records.
- Produce a minimized JSON report and hash-linked audit events.
- Explain the professional boundaries of the final portfolio project.

## 🧠 Layman Explanation

This final capstone is the whole workshop table assembled. It imports fictional rows, checks money values, finds reconciliation issues, records safe audit events, and writes a report that avoids private fields.

The point is not to build a real fintech company in one file. The point is to prove that you can think like a careful developer around money-like data.

> Key mental model: an auditable toolkit connects calculations to evidence, tests, and honest limits.

## 🌍 Why This Matters

This capstone ties the Finance and Fintech realm together:

| Earlier Skill | Capstone Use |
|---|---|
| `Decimal` money values | Exact parsing and cent rounding |
| Ledgers and reconciliation | Reference and amount comparison |
| CSV imports | Local fictional data input |
| Audit trails | Hash-linked evidence events |
| Fraud-signal caution | Findings are review prompts only |
| Privacy design | Minimized report fields |
| Testing | Deterministic behavior checks |

The final project should be safe to share in a portfolio because it uses fictional local data, avoids live services, excludes secrets, and states its limits.

## 📚 Concept Walkthrough

| Step | Input | Output |
|---|---|---|
| Load rows | Fictional ledger and statement dictionaries | Typed records |
| Reconcile | Ledger and statement records | Review findings |
| Audit | Safe action summaries | Hash-linked events |
| Report | Counts, totals, findings, notices | Minimized JSON-ready dictionary |
| Test | Deterministic fixtures | Confidence in bounded behavior |

In a real repository, the code should be split into modules. This lesson keeps it in one file so learners can study the full flow before refactoring.

## 💻 Code Example

Save this as `auditable_finance_toolkit.py` and run it with `python auditable_finance_toolkit.py`. It uses only fictional in-memory data and writes no files unless you extend it.

```python
from __future__ import annotations

import hashlib
import json
import unittest
from dataclasses import asdict, dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


CENTS = Decimal("0.01")
GENESIS_HASH = "0" * 64


@dataclass(frozen=True)
class LedgerTransaction:
    transaction_id: str
    reference: str
    amount: Decimal
    category: str
    private_note: str


@dataclass(frozen=True)
class StatementLine:
    reference: str
    amount: Decimal


@dataclass(frozen=True)
class Finding:
    reference: str
    status: str


@dataclass(frozen=True)
class AuditEvent:
    sequence: int
    action: str
    safe_payload: dict[str, object]
    previous_hash: str
    event_hash: str


def parse_money(raw_value: str) -> Decimal:
    try:
        return Decimal(raw_value.strip()).quantize(CENTS, rounding=ROUND_HALF_UP)
    except (InvalidOperation, AttributeError) as error:
        raise ValueError(f"Invalid money value: {raw_value!r}") from error


def build_ledger(row: dict[str, str]) -> LedgerTransaction:
    required = ("transaction_id", "reference", "amount", "category")
    missing = [field for field in required if not row.get(field, "").strip()]
    if missing:
        raise ValueError(f"Missing ledger fields: {', '.join(missing)}")
    return LedgerTransaction(
        transaction_id=row["transaction_id"].strip(),
        reference=row["reference"].strip(),
        amount=parse_money(row["amount"]),
        category=row["category"].strip().lower(),
        private_note=row.get("private_note", "").strip(),
    )


def build_statement(row: dict[str, str]) -> StatementLine:
    if not row.get("reference", "").strip():
        raise ValueError("Statement reference is required")
    return StatementLine(reference=row["reference"].strip(), amount=parse_money(row["amount"]))


def reconcile(ledger: list[LedgerTransaction], statement: list[StatementLine]) -> list[Finding]:
    ledger_by_reference = {transaction.reference: transaction for transaction in ledger}
    statement_by_reference = {line.reference: line for line in statement}
    findings: list[Finding] = []

    for transaction in ledger:
        line = statement_by_reference.get(transaction.reference)
        if line is None:
            findings.append(Finding(transaction.reference, "missing_statement"))
        elif transaction.amount != line.amount:
            findings.append(Finding(transaction.reference, "amount_mismatch"))

    for line in statement:
        if line.reference not in ledger_by_reference:
            findings.append(Finding(line.reference, "missing_ledger"))

    return sorted(findings, key=lambda finding: (finding.status, finding.reference))


def canonical_json(data: dict[str, object]) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":"))


def make_event(sequence: int, action: str, safe_payload: dict[str, object], previous_hash: str) -> AuditEvent:
    body = {
        "sequence": sequence,
        "action": action,
        "safe_payload": safe_payload,
        "previous_hash": previous_hash,
    }
    event_hash = hashlib.sha256(canonical_json(body).encode("utf-8")).hexdigest()
    return AuditEvent(sequence, action, safe_payload, previous_hash, event_hash)


def net_total(ledger: list[LedgerTransaction]) -> Decimal:
    return sum((transaction.amount for transaction in ledger), Decimal("0.00")).quantize(CENTS)


def build_report(
    ledger: list[LedgerTransaction],
    findings: list[Finding],
    events: list[AuditEvent],
) -> dict[str, object]:
    status_counts: dict[str, int] = {}
    for finding in findings:
        status_counts[finding.status] = status_counts.get(finding.status, 0) + 1

    return {
        "schema_version": 1,
        "transaction_count": len(ledger),
        "net_total": str(net_total(ledger)),
        "finding_count": len(findings),
        "finding_status_counts": dict(sorted(status_counts.items())),
        "audit_event_count": len(events),
        "latest_audit_hash": events[-1].event_hash if events else GENESIS_HASH,
        "privacy_notice": "Raw private notes and account-like labels are excluded.",
        "project_notice": "Educational portfolio evidence only; not financial, legal, tax, banking, investment, or compliance advice.",
    }


def run_demo() -> dict[str, object]:
    ledger_rows = [
        {"transaction_id": "tx-001", "reference": "invoice-100", "amount": "125.005", "category": "income", "private_note": "demo"},
        {"transaction_id": "tx-002", "reference": "fee-200", "amount": "-2.50", "category": "fees", "private_note": "demo"},
        {"transaction_id": "tx-003", "reference": "rent-300", "amount": "-80.00", "category": "housing", "private_note": "demo"},
    ]
    statement_rows = [
        {"reference": "invoice-100", "amount": "125.01"},
        {"reference": "fee-200", "amount": "-2.00"},
        {"reference": "external-999", "amount": "-9.00"},
    ]
    ledger = [build_ledger(row) for row in ledger_rows]
    statement = [build_statement(row) for row in statement_rows]
    findings = reconcile(ledger, statement)
    first = make_event(1, "import_records", {"ledger_rows": len(ledger), "statement_rows": len(statement)}, GENESIS_HASH)
    second = make_event(2, "reconcile", {"finding_count": len(findings)}, first.event_hash)
    return build_report(ledger, findings, [first, second])


class AuditableFinanceToolkitTests(unittest.TestCase):
    def test_demo_report_has_expected_counts_and_total(self) -> None:
        report = run_demo()

        self.assertEqual(report["transaction_count"], 3)
        self.assertEqual(report["net_total"], "42.51")
        self.assertEqual(report["finding_status_counts"], {"amount_mismatch": 1, "missing_ledger": 1, "missing_statement": 1})

    def test_report_excludes_private_notes(self) -> None:
        report_text = repr(run_demo())

        self.assertNotIn("private_note", report_text)
        self.assertNotIn("demo", report_text)

    def test_audit_hash_is_sha256_sized(self) -> None:
        report = run_demo()

        self.assertEqual(len(str(report["latest_audit_hash"])), 64)

    def test_invalid_money_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            parse_money("12.3x")


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2, sort_keys=True))
    unittest.main(argv=["auditable_finance_toolkit"], exit=False)
```

When this code runs, learners should see a minimized report and a passing test suite. The same concepts can later be split into a package with `money.py`, `ledger.py`, `reconcile.py`, `audit.py`, `report.py`, `cli.py`, and `tests/`.

## ⚠️ Common Mistakes

- Treating the capstone as a production fintech service.
- Adding live APIs, real credentials, or real account exports to a beginner portfolio.
- Writing audit events that include raw private notes.
- Skipping tests because the demo output "looks right."
- Hiding limitations from the README or final presentation.

## 💡 Reminder

The final capstone should be boring in the best way: local, deterministic, explainable, tested, and honest.

## 🧼 Clean-Code Lens

- Refactor the single-file lesson into modules after understanding the flow.
- Keep `Decimal` parsing at the boundary where text becomes money.
- Keep audit payloads minimized.
- Keep reports allowlisted and stable.
- Keep test fixtures fictional and deterministic.
- Keep portfolio claims bounded to educational engineering evidence.

## 🧪 Practice Tasks

1. Split the code into `money.py`, `ledger.py`, `reconcile.py`, `audit.py`, and `report.py`.
2. Add a CSV loader that uses `csv.DictReader` with fictional local files.
3. Add a CLI command that writes the minimized report to a chosen path.
4. Add a hash-chain validation function and test a tampered event.
5. Draft a portfolio README with setup steps, sample output, tests, and limitations.

## ✅ Knowledge Check

1. Which earlier Finance lessons does this capstone combine?
2. Why does the report include the latest audit hash instead of every event payload?
3. Why does the test suite check that private notes are absent?
4. Why should live financial APIs stay out of this beginner capstone?
5. What should the learner do before presenting this as a portfolio project?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  INCLUDE: Decimal, ledger, reconciliation, audit, privacy, testing
END

QUESTION 2
BEGIN
  CONSIDER: summary evidence, minimized report, traceability
END

QUESTION 3
BEGIN
  CONSIDER: privacy boundary, report leak prevention, regression test
END

QUESTION 4
BEGIN
  CONSIDER: secrets, changing data, permissions, repeatability
END

QUESTION 5
BEGIN
  PREPARE: README, tests, sample output, limitations, fictional fixtures
END
```

## 🔗 Resources

- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- The capstone integrates money safety, reconciliation, audit evidence, privacy, CLI thinking, and testing.
- A portfolio-ready finance project should be local, fictional, deterministic, and clearly bounded.
- Honest limitations and deterministic tests make the project easier to trust.
