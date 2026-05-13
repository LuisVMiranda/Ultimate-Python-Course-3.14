# 02 - Grouping Expenses by Month and Category

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Group fictional expenses by monthly period.
- Summarize categories with `Decimal` totals.
- Fill missing months intentionally.
- Keep grouping logic separate from file input and display output.
- Explain why missing periods should not disappear silently.

## 🧠 Layman Explanation

Grouping expenses is like sorting receipts into labeled envelopes. One envelope is `2026-01 groceries`, another is `2026-01 transportation`, and another is `2026-02 groceries`.

The important part is that every receipt goes into the correct envelope, and empty envelopes still matter when the report needs a complete timeline.

> Key mental model: grouping is organized counting, and missing groups are part of the story.

## 🌍 Why This Matters

Professional finance reports often summarize many small records into a smaller table. If the grouping is wrong, every downstream chart, dashboard, or decision-support report becomes suspicious.

| Grouping Choice | Good For | Watch Out |
|---|---|---|
| Month total | Overall spending trend | Hides category movement |
| Category total | Spending composition | Hides time movement |
| Month and category | Useful trend detail | Needs careful missing-period handling |
| Raw transaction list | Audit detail | Too noisy for a summary |

## 📚 Concept Walkthrough

Use a dictionary keyed by month, then another dictionary keyed by category. This makes the result easy to inspect and easy to convert into JSON later.

| Key | Example | Meaning |
|---|---|---|
| Month key | `2026-03` | All rows in March 2026 |
| Category key | `groceries` | A normalized spending category |
| Total | `Decimal("184.20")` | Exact money-like sum |
| Missing month | `2026-04` with zero totals | The period existed, but no rows appeared |

## 💻 Code Example

```python
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class Expense:
    spent_on: date
    category: str
    amount: Decimal

    @property
    def month_key(self) -> str:
        return f"{self.spent_on.year:04d}-{self.spent_on.month:02d}"


def month_range(start: str, end: str) -> list[str]:
    start_year, start_month = [int(part) for part in start.split("-")]
    end_year, end_month = [int(part) for part in end.split("-")]
    months: list[str] = []
    year, month = start_year, start_month
    while (year, month) <= (end_year, end_month):
        months.append(f"{year:04d}-{month:02d}")
        month += 1
        if month == 13:
            year += 1
            month = 1
    return months


def summarize_by_month_and_category(
    expenses: list[Expense],
    start_month: str,
    end_month: str,
) -> dict[str, dict[str, Decimal]]:
    grouped: dict[str, dict[str, Decimal]] = {
        month: defaultdict(lambda: Decimal("0.00")) for month in month_range(start_month, end_month)
    }
    allowed_months = set(grouped)
    for expense in expenses:
        if expense.month_key not in allowed_months:
            raise ValueError(f"expense outside report range: {expense.month_key}")
        grouped[expense.month_key][expense.category] += expense.amount
    return {month: dict(categories) for month, categories in grouped.items()}


sample_expenses = [
    Expense(date(2026, 1, 5), "groceries", Decimal("42.10")),
    Expense(date(2026, 1, 12), "transportation", Decimal("18.00")),
    Expense(date(2026, 3, 2), "groceries", Decimal("50.00")),
]

summary = summarize_by_month_and_category(sample_expenses, "2026-01", "2026-03")
print(summary["2026-02"])
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Only creating months that have rows | Charts may hide gaps | Build the expected month range first |
| Mixing category capitalization | `Food` and `food` split totals | Normalize category text |
| Summing with `float` | Cents can drift | Use `Decimal` |
| Letting out-of-range rows in | The report scope becomes unclear | Raise a validation error |
| Combining grouping and printing | Harder to test | Return data first, render later |

## 💡 Reminder

A missing month is not always zero activity. It may also mean missing data, so make the report scope visible.

## 🧼 Clean-Code Lens

- Build the expected period range before processing rows.
- Normalize category names before grouping.
- Return structured data instead of printed strings.
- Validate out-of-range rows close to the grouping step.
- Keep the grouping function deterministic and easy to test.

## 🧪 Practice Tasks

1. Add a fictional February expense and check that `2026-02` is no longer empty.
2. Add a second January grocery expense and confirm the category total increases.
3. Explain why the function raises an error for out-of-range months.
4. Modify the sample data to include a `utilities` category.
5. Write one test idea for the `month_range()` function.

## ✅ Knowledge Check

1. Why should a report sometimes include months with no rows?
2. What data type should hold money-like category totals?
3. Why should category text be normalized before grouping?
4. What is the benefit of returning structured data instead of printing inside the grouping function?
5. What risk appears when an out-of-range row is silently included?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: complete timeline, Decimal totals, normalized categories
  WATCH: hidden gaps, out-of-range records, testability
END

PRACTICE
BEGIN
  CHANGE: sample expenses, categories, expected months
  VERIFY: totals and empty-period behavior
END
```

## 🔗 Resources

- [Official Python `collections` documentation](https://docs.python.org/3.14/library/collections.html)
- [Official Python `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)

## 🧭 Takeaways

- Grouping turns raw rows into report-ready structure.
- Missing months should be handled intentionally.
- Clean grouping code is separate, deterministic, and testable.
