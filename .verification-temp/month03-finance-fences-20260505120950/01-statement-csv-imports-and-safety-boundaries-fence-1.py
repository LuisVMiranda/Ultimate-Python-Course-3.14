from __future__ import annotations

import csv
from io import StringIO

REQUIRED_COLUMNS = {"posted_on", "description", "amount"}


def read_statement_preview(csv_text: str) -> list[dict[str, str]]:
    reader = csv.DictReader(StringIO(csv_text))
    if reader.fieldnames is None:
        raise ValueError("statement CSV must include a header row")

    missing = REQUIRED_COLUMNS.difference(reader.fieldnames)
    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"statement CSV is missing required columns: {names}")

    rows: list[dict[str, str]] = []
    for line_number, row in enumerate(reader, start=2):
        description = (row.get("description") or "").strip()
        amount = (row.get("amount") or "").strip()
        if not description or not amount:
            raise ValueError(f"line {line_number}: description and amount are required")
        rows.append(
            {
                "line_number": str(line_number),
                "posted_on": (row.get("posted_on") or "").strip(),
                "description_preview": description[:24],
                "amount": amount,
            }
        )
    return rows


sample = """posted_on,description,amount
2026-05-01,Fictional paycheck,1500.00
2026-05-02,Fictional grocery shop,-82.45
"""

if __name__ == "__main__":
    for preview in read_statement_preview(sample):
        print(preview)