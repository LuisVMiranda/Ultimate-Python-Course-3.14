from __future__ import annotations

import csv
from decimal import Decimal, InvalidOperation
from io import StringIO


APPROVED_MONTHLY_SUMMARY_FIELDS = ("month", "category", "amount", "currency")


def parse_amount(raw_value: str) -> Decimal:
    try:
        amount = Decimal(raw_value)
    except InvalidOperation as exc:
        raise ValueError(f"invalid amount: {raw_value!r}") from exc
    if amount < Decimal("0"):
        raise ValueError("amount must be non-negative for this summary")
    return amount


def minimize_record(record: dict[str, str], allowed_fields: tuple[str, ...]) -> dict[str, str]:
    missing = [field for field in allowed_fields if not record.get(field, "").strip()]
    if missing:
        raise ValueError(f"record is missing required fields: {', '.join(missing)}")
    return {field: record[field].strip() for field in allowed_fields}


def build_monthly_summary_rows(csv_text: str) -> list[dict[str, str]]:
    reader = csv.DictReader(StringIO(csv_text))
    minimized_rows: list[dict[str, str]] = []

    for row_number, row in enumerate(reader, start=2):
        minimized = minimize_record(row, APPROVED_MONTHLY_SUMMARY_FIELDS)
        parse_amount(minimized["amount"])
        minimized_rows.append(minimized)

    return minimized_rows


if __name__ == "__main__":
    sample = """customer_name,account_id,month,category,amount,currency,private_note
Mina Park,ACCT-100,2026-04,Groceries,82.14,USD,do not export
Mina Park,ACCT-100,2026-04,Transport,25.00,USD,do not export
"""
    print(build_monthly_summary_rows(sample))