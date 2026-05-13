# 06 - Bank Statement Matcher Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local bank statement matcher CLI with `argparse`.
- Read fictional ledger and statement CSV files.
- Validate dates, money values, required columns, and duplicates.
- Produce exact, review-needed, and unmatched reconciliation sections.
- Test the capstone with deterministic local fixtures.

## 🧠 Layman Explanation

This capstone is a careful matching desk. It reads your fictional ledger, reads a fictional statement export, checks both files, pairs what clearly matches, and writes down what still needs attention.

> Key mental model: reconciliation is not magic matching. It is a transparent checklist of agreements, gaps, and review items.

The tool is educational. It does not connect to banks, handle real account credentials, provide financial advice, or replace regulated reconciliation systems.

## 🌍 Why This Matters

CSV reconciliation is a practical portfolio project because it combines real job skills: file imports, validation, exact money handling, reporting, privacy, tests, and command-line automation.

| Capstone Part | Professional Habit |
|---|---|
| CSV readers | Require headers and row-level validation. |
| `Decimal` money | Avoid binary floating-point cents errors. |
| Duplicate checks | Stop repeated statement rows before matching. |
| Matching categories | Separate confirmed matches from review candidates. |
| Tests | Prove the tool works on safe fictional files. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Capstone CLI | Command-line project tying the month together | `reconcile --ledger ... --statement ...` |
| Acceptance criteria | Behaviors the project must satisfy | Parse, validate, match, report, test |
| Fixture | Small sample file for tests | Use fictional CSV rows |
| Review candidate | Possible match requiring human judgment | Same amount within a date window |

## 💻 Code Example

```python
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
```

The capstone is still small, but it demonstrates a realistic workflow: import, validate, reconcile, report, and test. Each stage has a clear purpose and can be improved later.

## ⚠️ Common Mistakes

- Allowing the CLI to process real bank files while learning.
- Using `float` for imported money.
- Treating review candidates as confirmed matches.
- Forgetting duplicate statement detection.
- Printing full descriptions in every unmatched section.
- Adding fuzzy matching before exact matching and tests are stable.

## 💡 Reminder

A portfolio finance tool should be boring in the best way: explicit inputs, exact money, clear reports, and tests that explain the promise.

## 🧼 Clean-Code Lens

- Keep parsing, matching, reporting, and CLI code in separate functions.
- Use dataclasses for typed records.
- Validate before reconciling.
- Keep output structured as JSON-friendly data.
- Use workspace-local fictional fixtures in tests.
- Document that this is not financial, tax, investment, or banking advice.

## 🧪 Practice Tasks

1. Add a `--strict-dates` option that disables review-window candidates.
2. Add a `currency` column and reject mismatched currencies.
3. Export the report to Markdown after the JSON output works.
4. Add tests for invalid dates, missing headers, and amount symbols.
5. Write a README for the capstone that describes scope, privacy boundaries, and acceptance criteria.

## ✅ Knowledge Check

1. What are the five main stages of the capstone?
2. Why does `parse_statement()` reject duplicates before matching?
3. Why does the report keep exact matches separate from review-needed candidates?
4. Why are descriptions previewed instead of fully printed?
5. What test would you add before trusting currency support?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: import, validate, match, report, test
END

CHECK 2
BEGIN
  CONSIDER: repeated exports, double-counting, audit warning
END

CHECK 3
BEGIN
  CONSIDER: confirmed vs possible, human review, risk control
END

CHECK 4
BEGIN
  CONSIDER: privacy, minimization, useful but restrained report
END

CHECK 5
BEGIN
  CONSIDER: same amount, different currency, rejection path, report
END
```

## 🔗 Resources

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- CSV reconciliation is a realistic beginner fintech project.
- Exact matching, review candidates, and unmatched rows need separate report sections.
- Duplicate detection protects the matcher from repeated statement lines.
- Privacy-aware reporting matters even when the examples are fictional.
- Deterministic tests make the capstone portfolio-ready.
