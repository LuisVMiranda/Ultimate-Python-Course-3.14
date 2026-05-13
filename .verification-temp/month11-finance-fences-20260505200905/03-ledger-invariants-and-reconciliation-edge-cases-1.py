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