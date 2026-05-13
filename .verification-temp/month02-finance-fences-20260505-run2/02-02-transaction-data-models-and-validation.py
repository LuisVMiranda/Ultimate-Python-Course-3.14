from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
import unittest

MONEY_PLACES = Decimal("0.01")
VALID_TYPES = {"income", "expense", "transfer", "correction"}


def parse_money(raw: str) -> Decimal:
    try:
        value = Decimal(raw).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid money value: {raw!r}") from exc
    return value


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    posted_on: date
    transaction_type: str
    category: str
    description: str
    amount: Decimal

    def validate(self) -> None:
        if not self.transaction_id.strip():
            raise ValueError("transaction_id is required")
        if self.transaction_type not in VALID_TYPES:
            raise ValueError("transaction_type is not recognized")
        if not self.category.strip():
            raise ValueError("category is required")
        if self.transaction_type == "income" and self.amount <= Decimal("0.00"):
            raise ValueError("income amount must be positive")
        if self.transaction_type == "expense" and self.amount >= Decimal("0.00"):
            raise ValueError("expense amount must be negative")


class TransactionValidationTests(unittest.TestCase):
    def test_rejects_positive_expense(self) -> None:
        item = Transaction(
            transaction_id="tx-001",
            posted_on=date.fromisoformat("2026-05-02"),
            transaction_type="expense",
            category="food",
            description="Groceries",
            amount=parse_money("20.00"),
        )

        with self.assertRaisesRegex(ValueError, "expense amount"):
            item.validate()


if __name__ == "__main__":
    unittest.main()
