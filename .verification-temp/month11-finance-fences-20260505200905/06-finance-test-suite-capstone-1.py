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