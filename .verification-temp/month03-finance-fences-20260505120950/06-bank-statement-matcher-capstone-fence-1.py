from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from io import StringIO
import json
from pathlib import Path
import shutil
import unittest

MONEY_PLACES = Decimal("0.01")
LEDGER_COLUMNS = {"transaction_id", "posted_on", "description", "amount"}
STATEMENT_COLUMNS = {"statement_id", "posted_on", "description", "amount"}


def parse_money(raw: str) -> Decimal:
    value = raw.strip()
    if "$" in value or "," in value:
        raise ValueError("amount must be plain decimal text")
    try:
        return Decimal(value).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid amount: {raw!r}") from exc


def preview_text(value: str, limit: int = 18) -> str:
    clean = " ".join(value.split())
    return clean if len(clean) <= limit else clean[:limit] + "..."


@dataclass(frozen=True)
class LedgerTransaction:
    transaction_id: str
    posted_on: date
    description: str
    amount: Decimal


@dataclass(frozen=True)
class StatementRow:
    statement_id: str
    posted_on: date
    description: str
    amount: Decimal

    def duplicate_key(self) -> tuple[str, str, str]:
        return (self.posted_on.isoformat(), str(self.amount), self.statement_id.casefold())


def read_csv_records(csv_text: str, required: set[str]) -> list[dict[str, str]]:
    reader = csv.DictReader(StringIO(csv_text))
    if reader.fieldnames is None:
        raise ValueError("CSV must include headers")
    missing = required.difference(reader.fieldnames)
    if missing:
        raise ValueError(f"missing columns: {', '.join(sorted(missing))}")
    return [dict(row) for row in reader]


def parse_ledger(csv_text: str) -> list[LedgerTransaction]:
    records: list[LedgerTransaction] = []
    for line_number, row in enumerate(read_csv_records(csv_text, LEDGER_COLUMNS), start=2):
        try:
            tx_id = row["transaction_id"].strip()
            description = row["description"].strip()
            if not tx_id or not description:
                raise ValueError("transaction_id and description are required")
            records.append(
                LedgerTransaction(
                    transaction_id=tx_id,
                    posted_on=date.fromisoformat(row["posted_on"].strip()),
                    description=description,
                    amount=parse_money(row["amount"]),
                )
            )
        except ValueError as exc:
            raise ValueError(f"ledger line {line_number}: {exc}") from exc
    return records


def parse_statement(csv_text: str) -> list[StatementRow]:
    records: list[StatementRow] = []
    seen: set[tuple[str, str, str]] = set()
    for line_number, row in enumerate(read_csv_records(csv_text, STATEMENT_COLUMNS), start=2):
        try:
            statement_id = row["statement_id"].strip()
            description = row["description"].strip()
            if not statement_id or not description:
                raise ValueError("statement_id and description are required")
            record = StatementRow(
                statement_id=statement_id,
                posted_on=date.fromisoformat(row["posted_on"].strip()),
                description=description,
                amount=parse_money(row["amount"]),
            )
        except ValueError as exc:
            raise ValueError(f"statement line {line_number}: {exc}") from exc
        key = record.duplicate_key()
        if key in seen:
            raise ValueError(f"statement line {line_number}: duplicate statement row")
        seen.add(key)
        records.append(record)
    return records


def days_apart(left: date, right: date) -> int:
    return abs((left - right).days)


def reconcile(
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
        else:
            unmatched_ledger.append(
                {
                    "transaction_id": tx.transaction_id,
                    "amount": str(tx.amount),
                    "description_preview": preview_text(tx.description),
                }
            )

    return {
        "exact": exact,
        "review_needed": review_needed,
        "unmatched_ledger": unmatched_ledger,
        "unmatched_statement": [
            {
                "statement_id": row.statement_id,
                "amount": str(row.amount),
                "description_preview": preview_text(row.description),
            }
            for row in unused_statement.values()
        ],
    }


def build_report(matches: dict[str, list[dict[str, str]]]) -> dict[str, object]:
    return {
        "summary": {name: len(rows) for name, rows in matches.items()},
        "matches": matches,
    }


def run(argv: list[str]) -> str:
    parser = argparse.ArgumentParser(description="Reconcile fictional ledger and statement CSV files.", color=False)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--statement", type=Path, required=True)
    parser.add_argument("--review-window-days", type=int, default=2)
    args = parser.parse_args(argv)

    ledger = parse_ledger(args.ledger.read_text(encoding="utf-8"))
    statement = parse_statement(args.statement.read_text(encoding="utf-8"))
    report = build_report(reconcile(ledger, statement, args.review_window_days))
    return json.dumps(report, indent=2, sort_keys=True)


class BankStatementMatcherTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture_root = Path(".verification-temp") / "bank-statement-matcher-tests"
        if self.fixture_root.exists():
            shutil.rmtree(self.fixture_root)
        self.fixture_root.mkdir(parents=True)

    def tearDown(self) -> None:
        if self.fixture_root.exists():
            shutil.rmtree(self.fixture_root)

    def test_reconciles_exact_and_review_needed_rows(self) -> None:
        ledger_path = self.fixture_root / "ledger.csv"
        statement_path = self.fixture_root / "statement.csv"
        ledger_path.write_text(
            "transaction_id,posted_on,description,amount\n"
            "tx-1,2026-05-02,Fictional grocery,-82.45\n"
            "tx-2,2026-05-03,Fictional utility,-45.00\n",
            encoding="utf-8",
        )
        statement_path.write_text(
            "statement_id,posted_on,description,amount\n"
            "stmt-1,2026-05-02,Fictional grocery export,-82.45\n"
            "stmt-2,2026-05-05,Fictional utility export,-45.00\n",
            encoding="utf-8",
        )

        report = json.loads(run(["--ledger", str(ledger_path), "--statement", str(statement_path)]))

        self.assertEqual(report["summary"]["exact"], 1)
        self.assertEqual(report["summary"]["review_needed"], 1)
        self.assertEqual(report["matches"]["review_needed"][0]["reason"], "same amount within date window")

    def test_rejects_duplicate_statement_rows(self) -> None:
        duplicate_statement = (
            "statement_id,posted_on,description,amount\n"
            "stmt-1,2026-05-02,Fictional grocery,-82.45\n"
            "stmt-1,2026-05-02,Fictional grocery,-82.45\n"
        )

        with self.assertRaisesRegex(ValueError, "duplicate statement row"):
            parse_statement(duplicate_statement)


if __name__ == "__main__":
    unittest.main()