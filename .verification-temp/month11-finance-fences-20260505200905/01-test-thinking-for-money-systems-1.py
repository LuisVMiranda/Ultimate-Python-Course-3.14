from __future__ import annotations

import unittest
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class LedgerEntry:
    entry_id: str
    kind: str
    amount: Decimal


def calculate_balance(entries: list[LedgerEntry]) -> Decimal:
    balance = Decimal("0.00")
    for entry in entries:
        if entry.kind == "income":
            balance += entry.amount
        elif entry.kind == "expense":
            balance -= entry.amount
        else:
            raise ValueError(f"Unknown entry kind: {entry.kind}")
    return balance


class BalanceTests(unittest.TestCase):
    def test_income_minus_expenses_returns_expected_balance(self) -> None:
        entries = [
            LedgerEntry("tx-001", "income", Decimal("100.00")),
            LedgerEntry("tx-002", "expense", Decimal("35.50")),
            LedgerEntry("tx-003", "expense", Decimal("10.25")),
        ]

        result = calculate_balance(entries)

        self.assertEqual(result, Decimal("54.25"))

    def test_unknown_entry_kind_is_rejected(self) -> None:
        entries = [LedgerEntry("tx-004", "transfer-ish", Decimal("12.00"))]

        with self.assertRaises(ValueError):
            calculate_balance(entries)


if __name__ == "__main__":
    unittest.main()