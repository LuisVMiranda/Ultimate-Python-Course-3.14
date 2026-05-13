from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


CENTS = Decimal("0.01")


@dataclass(frozen=True)
class LedgerTransaction:
    transaction_id: str
    reference: str
    amount: Decimal
    category: str


@dataclass(frozen=True)
class StatementLine:
    reference: str
    amount: Decimal


@dataclass(frozen=True)
class ReconciliationFinding:
    reference: str
    status: str
    ledger_amount: str | None = None
    statement_amount: str | None = None


def parse_money(raw_value: str) -> Decimal:
    try:
        value = Decimal(raw_value.strip())
    except (InvalidOperation, AttributeError) as error:
        raise ValueError(f"Invalid money value: {raw_value!r}") from error
    return value.quantize(CENTS, rounding=ROUND_HALF_UP)


def build_transaction(row: dict[str, str]) -> LedgerTransaction:
    required = ("transaction_id", "reference", "amount", "category")
    missing = [name for name in required if not row.get(name, "").strip()]
    if missing:
        raise ValueError(f"Missing ledger fields: {', '.join(missing)}")
    return LedgerTransaction(
        transaction_id=row["transaction_id"].strip(),
        reference=row["reference"].strip(),
        amount=parse_money(row["amount"]),
        category=row["category"].strip().lower(),
    )


def build_statement_line(row: dict[str, str]) -> StatementLine:
    if not row.get("reference", "").strip():
        raise ValueError("Statement reference is required")
    return StatementLine(reference=row["reference"].strip(), amount=parse_money(row["amount"]))


def reconcile(
    ledger: list[LedgerTransaction],
    statement: list[StatementLine],
) -> list[ReconciliationFinding]:
    ledger_by_reference = {item.reference: item for item in ledger}
    statement_by_reference = {item.reference: item for item in statement}
    findings: list[ReconciliationFinding] = []

    for transaction in ledger:
        statement_line = statement_by_reference.get(transaction.reference)
        if statement_line is None:
            findings.append(ReconciliationFinding(transaction.reference, "missing_statement", str(transaction.amount), None))
        elif transaction.amount != statement_line.amount:
            findings.append(
                ReconciliationFinding(
                    transaction.reference,
                    "amount_mismatch",
                    str(transaction.amount),
                    str(statement_line.amount),
                )
            )

    for statement_line in statement:
        if statement_line.reference not in ledger_by_reference:
            findings.append(ReconciliationFinding(statement_line.reference, "missing_ledger", None, str(statement_line.amount)))

    return sorted(findings, key=lambda finding: (finding.status, finding.reference))


if __name__ == "__main__":
    ledger_rows = [
        {"transaction_id": "tx-001", "reference": "invoice-100", "amount": "125.005", "category": "income"},
        {"transaction_id": "tx-002", "reference": "fee-200", "amount": "-2.50", "category": "fees"},
    ]
    statement_rows = [
        {"reference": "invoice-100", "amount": "125.01"},
        {"reference": "external-999", "amount": "-9.00"},
    ]
    ledger = [build_transaction(row) for row in ledger_rows]
    statement = [build_statement_line(row) for row in statement_rows]
    print(reconcile(ledger, statement))