# 03 - Normalization, Duplicates, and Import Audit Trails

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Normalize statement descriptions without destroying the original row.
- Build stable duplicate keys for imported statement lines.
- Explain why duplicate detection matters before reconciliation.
- Produce a small import audit summary.
- Keep private financial details out of broad reports.

## 🧠 Layman Explanation

Two statement rows can look slightly different but still describe the same activity. Extra spaces, different capitalization, or repeated exports can confuse a matcher.

> Key mental model: normalize for comparison, preserve originals for audit.

Normalization helps the program compare rows. It should not erase the original imported facts that a reviewer may need later.

## 🌍 Why This Matters

Teams often receive the same statement export more than once. If an import tool adds duplicate rows, balances and reconciliation reports become misleading. A duplicate check is a practical safety rail.

| Concern | Why It Matters | Safe Habit |
|---|---|---|
| Whitespace | Descriptions may contain extra spaces | Normalize comparison text. |
| Case | Vendors may export mixed casing | Compare lowercase normalized text. |
| Duplicate rows | Re-imports can repeat statement lines | Build a stable duplicate key. |
| Auditability | Reviewers may need the original wording | Store original and normalized values separately. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Normalization | Converting data into a comparison-friendly form | Collapse spaces and lowercase descriptions |
| Duplicate key | Tuple of fields that should uniquely identify a row | Date, amount, reference, normalized description |
| Audit trail | Record of what was imported and checked | Count rows, duplicates, and warnings |
| Data minimization | Sharing only what a report needs | Use short previews outside detailed review |

## 💻 Code Example

```python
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
```

This duplicate key is intentionally conservative. Real systems may have bank-provided unique IDs, but this beginner example shows how to protect a local import before relying on it.

## ⚠️ Common Mistakes

- Deleting duplicate-looking rows without a review step.
- Normalizing descriptions and then losing the original text.
- Building duplicate keys from description alone.
- Treating duplicate detection as reconciliation.
- Printing full transaction descriptions in an audit summary meant for broad sharing.

## 💡 Reminder

Duplicate detection should flag rows for review. It should not silently destroy financial evidence.

## 🧼 Clean-Code Lens

- Put normalization in one named function.
- Use tuples for stable duplicate keys.
- Keep audit summaries structured.
- Include counts before detailed duplicate previews.
- Preserve original row data for later review.

## 🧪 Practice Tasks

1. Add `currency` to the duplicate key.
2. Change the duplicate preview length to 10 characters and explain the privacy tradeoff.
3. Add a warning when `reference` is shorter than five characters.
4. Write a test where two rows share a description but have different amounts.
5. Explain why duplicate detection happens before matching.

## ✅ Knowledge Check

1. What is the difference between normalization and deletion?
2. Why does the duplicate key include more than the description?
3. Why should the original description be preserved?
4. What does `duplicate_count` tell a reviewer?
5. Why are broad audit summaries privacy-sensitive?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: comparison form, original evidence, no silent removal
END

CHECK 2
BEGIN
  CONSIDER: collisions, date, amount, reference, description
END

CHECK 3
BEGIN
  CONSIDER: audit review, source record, traceability
END

CHECK 4
BEGIN
  CONSIDER: import quality, repeated exports, review queue
END

CHECK 5
BEGIN
  CONSIDER: private purchases, account clues, minimization
END
```

## 🔗 Resources

- [Python 3.14 `re` documentation](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)

## 🧭 Takeaways

- Normalization supports comparison but should not replace source facts.
- Duplicate checks protect reconciliation from repeated imports.
- Audit summaries should be useful, structured, and privacy-aware.
- A stable duplicate key is a simple professional habit.
