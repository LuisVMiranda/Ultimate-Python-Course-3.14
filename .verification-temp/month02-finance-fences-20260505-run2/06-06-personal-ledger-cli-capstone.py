from __future__ import annotations

import argparse
from dataclasses import dataclass, asdict
from datetime import date
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
from collections import defaultdict
import unittest
import shutil

MONEY_PLACES = Decimal("0.01")
VALID_TYPES = {"income", "expense"}


def parse_money(raw: str) -> Decimal:
    try:
        return Decimal(raw).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid money value: {raw!r}") from exc


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    posted_on: str
    transaction_type: str
    category: str
    description: str
    amount: str

    def decimal_amount(self) -> Decimal:
        return parse_money(self.amount)

    def validate(self) -> None:
        if not self.transaction_id.strip():
            raise ValueError("transaction_id is required")
        date.fromisoformat(self.posted_on)
        if self.transaction_type not in VALID_TYPES:
            raise ValueError("transaction_type must be income or expense")
        if not self.category.strip():
            raise ValueError("category is required")
        if not self.description.strip():
            raise ValueError("description is required")
        amount = self.decimal_amount()
        if self.transaction_type == "income" and amount <= Decimal("0.00"):
            raise ValueError("income amount must be positive")
        if self.transaction_type == "expense" and amount >= Decimal("0.00"):
            raise ValueError("expense amount must be negative")


def load_transactions(path: Path) -> list[Transaction]:
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("ledger file must contain a list")
    records = [Transaction(**item) for item in raw]
    for record in records:
        record.validate()
    return records


def save_transactions(path: Path, records: list[Transaction]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [asdict(record) for record in records]
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def add_transaction(path: Path, record: Transaction) -> str:
    record.validate()
    records = load_transactions(path)
    if any(existing.transaction_id == record.transaction_id for existing in records):
        raise ValueError("transaction_id already exists")
    save_transactions(path, [*records, record])
    return f"added {record.transaction_id}"


def summary_rows(records: list[Transaction]) -> list[dict[str, str]]:
    totals: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for record in records:
        totals[record.category] += record.decimal_amount()
    return [
        {"category": category, "total": str(total.quantize(MONEY_PLACES))}
        for category, total in sorted(totals.items())
    ]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage a fictional local personal ledger.", color=False)
    parser.add_argument("--ledger", type=Path, required=True)
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add")
    add_parser.add_argument("--id", required=True)
    add_parser.add_argument("--date", required=True)
    add_parser.add_argument("--type", choices=sorted(VALID_TYPES), required=True)
    add_parser.add_argument("--category", required=True)
    add_parser.add_argument("--description", required=True)
    add_parser.add_argument("--amount", required=True)

    subparsers.add_parser("summary")
    subparsers.add_parser("validate")
    return parser


def run(argv: list[str]) -> str:
    args = build_parser().parse_args(argv)
    if args.command == "add":
        record = Transaction(args.id, args.date, args.type, args.category, args.description, args.amount)
        return add_transaction(args.ledger, record)
    records = load_transactions(args.ledger)
    if args.command == "validate":
        return f"valid ledger: {len(records)} transactions"
    rows = summary_rows(records)
    balance = sum((Decimal(row["total"]) for row in rows), Decimal("0.00"))
    return json.dumps({"balance": str(balance.quantize(MONEY_PLACES)), "categories": rows}, sort_keys=True)


class PersonalLedgerCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture_root = Path(".verification-temp") / "personal-ledger-cli-tests"
        if self.fixture_root.exists():
            shutil.rmtree(self.fixture_root)
        self.fixture_root.mkdir(parents=True)

    def tearDown(self) -> None:
        if self.fixture_root.exists():
            shutil.rmtree(self.fixture_root)

    def test_add_and_summarize_fictional_transactions(self) -> None:
        ledger = self.fixture_root / "ledger.json"
        run(["--ledger", str(ledger), "add", "--id", "tx-001", "--date", "2026-05-01", "--type", "income", "--category", "income", "--description", "Fictional paycheck", "--amount", "1000.00"])
        run(["--ledger", str(ledger), "add", "--id", "tx-002", "--date", "2026-05-02", "--type", "expense", "--category", "food", "--description", "Groceries", "--amount", "-75.25"])

        report = json.loads(run(["--ledger", str(ledger), "summary"]))

        self.assertEqual(report["balance"], "924.75")
        self.assertEqual(report["categories"][0], {"category": "food", "total": "-75.25"})

    def test_rejects_duplicate_ids(self) -> None:
        ledger = self.fixture_root / "ledger.json"
        args = ["--ledger", str(ledger), "add", "--id", "tx-001", "--date", "2026-05-01", "--type", "income", "--category", "income", "--description", "Fictional paycheck", "--amount", "1000.00"]
        run(args)
        with self.assertRaisesRegex(ValueError, "already exists"):
            run(args)


if __name__ == "__main__":
    unittest.main()
