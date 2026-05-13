from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from io import StringIO

MONEY_PLACES = Decimal("0.01")
REQUIRED_COLUMNS = {"posted_on", "description", "amount", "reference"}


def parse_money(raw: str) -> Decimal:
    cleaned = raw.strip()
    if "$" in cleaned or "," in cleaned:
        raise ValueError("amount must be plain decimal text without symbols")
    try:
        return Decimal(cleaned).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid amount: {raw!r}") from exc


@dataclass(frozen=True)
class StatementRow:
    line_number: int
    posted_on: date
    description: str
    amount: Decimal
    reference: str


def parse_statement(csv_text: str) -> list[StatementRow]:
    reader = csv.DictReader(StringIO(csv_text))
    if reader.fieldnames is None:
        raise ValueError("statement CSV must include headers")
    missing = REQUIRED_COLUMNS.difference(reader.fieldnames)
    if missing:
        raise ValueError(f"missing columns: {', '.join(sorted(missing))}")

    parsed: list[StatementRow] = []
    for line_number, row in enumerate(reader, start=2):
        try:
            posted_on = date.fromisoformat((row["posted_on"] or "").strip())
            description = (row["description"] or "").strip()
            reference = (row["reference"] or "").strip()
            amount = parse_money(row["amount"] or "")
        except ValueError as exc:
            raise ValueError(f"line {line_number}: {exc}") from exc

        if not description:
            raise ValueError(f"line {line_number}: description is required")
        if not reference:
            raise ValueError(f"line {line_number}: reference is required")
        parsed.append(StatementRow(line_number, posted_on, description, amount, reference))
    return parsed


sample = """posted_on,description,amount,reference
2026-05-02,Fictional grocery shop,-82.45,stmt-100
"""

if __name__ == "__main__":
    print(parse_statement(sample)[0])