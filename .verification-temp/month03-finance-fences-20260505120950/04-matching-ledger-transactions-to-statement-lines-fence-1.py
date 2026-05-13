from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class LedgerTransaction:
    transaction_id: str
    posted_on: date
    amount: Decimal
    description: str


@dataclass(frozen=True)
class StatementRow:
    statement_id: str
    posted_on: date
    amount: Decimal
    description: str


def days_apart(left: date, right: date) -> int:
    return abs((left - right).days)


def match_transactions(
    ledger: list[LedgerTransaction],
    statement: list[StatementRow],
    review_window_days: int = 2,
) -> dict[str, list[dict[str, str]]]:
    unused_statement = {row.statement_id: row for row in statement}
    exact: list[dict[str, str]] = []
    review_needed: list[dict[str, str]] = []
    unmatched_ledger: list[dict[str, str]] = []

    for tx in ledger:
        exact_match = next(
            (
                row
                for row in unused_statement.values()
                if row.amount == tx.amount and row.posted_on == tx.posted_on
            ),
            None,
        )
        if exact_match is not None:
            exact.append({"transaction_id": tx.transaction_id, "statement_id": exact_match.statement_id})
            del unused_statement[exact_match.statement_id]
            continue

        candidate = next(
            (
                row
                for row in unused_statement.values()
                if row.amount == tx.amount and days_apart(row.posted_on, tx.posted_on) <= review_window_days
            ),
            None,
        )
        if candidate is not None:
            review_needed.append(
                {
                    "transaction_id": tx.transaction_id,
                    "statement_id": candidate.statement_id,
                    "reason": "same amount within date window",
                }
            )
            continue

        unmatched_ledger.append({"transaction_id": tx.transaction_id, "amount": str(tx.amount)})

    return {
        "exact": exact,
        "review_needed": review_needed,
        "unmatched_ledger": unmatched_ledger,
        "unmatched_statement": [
            {"statement_id": row.statement_id, "amount": str(row.amount)}
            for row in unused_statement.values()
        ],
    }


if __name__ == "__main__":
    ledger_rows = [LedgerTransaction("tx-1", date(2026, 5, 2), Decimal("-82.45"), "Groceries")]
    statement_rows = [StatementRow("stmt-1", date(2026, 5, 2), Decimal("-82.45"), "Fictional grocery")]
    print(match_transactions(ledger_rows, statement_rows))