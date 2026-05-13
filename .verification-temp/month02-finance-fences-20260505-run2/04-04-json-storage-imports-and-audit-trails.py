from dataclasses import dataclass
from datetime import date, datetime, UTC
from decimal import Decimal
import json
from pathlib import Path

MONEY_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    posted_on: date
    transaction_type: str
    category: str
    description: str
    amount: Decimal


def transaction_from_mapping(raw: dict[str, str]) -> Transaction:
    required = {"transaction_id", "posted_on", "transaction_type", "category", "description", "amount"}
    missing = sorted(required - raw.keys())
    if missing:
        raise ValueError(f"missing fields: {', '.join(missing)}")

    item = Transaction(
        transaction_id=raw["transaction_id"],
        posted_on=date.fromisoformat(raw["posted_on"]),
        transaction_type=raw["transaction_type"],
        category=raw["category"],
        description=raw["description"],
        amount=Decimal(raw["amount"]).quantize(MONEY_PLACES),
    )
    if item.transaction_type == "expense" and item.amount >= Decimal("0.00"):
        raise ValueError("expense amount must be negative")
    if item.transaction_type == "income" and item.amount <= Decimal("0.00"):
        raise ValueError("income amount must be positive")
    return item


def load_ledger(path: Path) -> tuple[list[Transaction], dict[str, str]]:
    raw_data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw_data, list):
        raise ValueError("ledger file must contain a list")

    transactions = [transaction_from_mapping(item) for item in raw_data]
    metadata = {
        "source_file": path.name,
        "imported_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "transaction_count": str(len(transactions)),
    }
    return transactions, metadata
