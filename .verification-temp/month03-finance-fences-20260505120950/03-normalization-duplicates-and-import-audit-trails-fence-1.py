from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import re


@dataclass(frozen=True)
class StatementRow:
    line_number: int
    posted_on: date
    description: str
    amount: Decimal
    reference: str

    def duplicate_key(self) -> tuple[str, str, str, str]:
        return (
            self.posted_on.isoformat(),
            str(self.amount),
            self.reference.strip().lower(),
            normalize_description(self.description),
        )


def normalize_description(description: str) -> str:
    collapsed = re.sub(r"\s+", " ", description.strip())
    return collapsed.casefold()


def import_audit(rows: list[StatementRow]) -> dict[str, object]:
    seen: set[tuple[str, str, str, str]] = set()
    duplicates: list[dict[str, str]] = []

    for row in rows:
        key = row.duplicate_key()
        if key in seen:
            duplicates.append(
                {
                    "line_number": str(row.line_number),
                    "posted_on": row.posted_on.isoformat(),
                    "amount": str(row.amount),
                    "description_preview": row.description[:18],
                }
            )
        seen.add(key)

    return {
        "row_count": len(rows),
        "unique_count": len(seen),
        "duplicate_count": len(duplicates),
        "duplicates": duplicates,
    }


if __name__ == "__main__":
    rows = [
        StatementRow(2, date(2026, 5, 2), "Fictional Grocery Shop", Decimal("-82.45"), "stmt-100"),
        StatementRow(3, date(2026, 5, 2), " fictional   grocery shop ", Decimal("-82.45"), "STMT-100"),
    ]
    print(import_audit(rows))