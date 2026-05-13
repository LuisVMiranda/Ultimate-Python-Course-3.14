# 01 - Time Series Mental Models and Date Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a time series in everyday language.
- Describe why financial reports need explicit date boundaries.
- Parse fictional expense dates with `datetime.date`.
- Identify missing or out-of-scope rows before summarizing.
- Keep time-series output educational rather than advisory.

## 🧠 Layman Explanation

A time series is a row of snapshots arranged by time. For expenses, it is like looking at a calendar where every month has a box and each box contains what happened during that month.

If the calendar boxes are unclear, the report becomes easy to misunderstand. A grocery purchase on March 31 and a rent payment on April 1 are only one day apart, but they belong to different monthly boxes.

> Key mental model: a financial time series is a calendar plus values, not just a list of numbers.

This course uses fictional local records only. The examples summarize patterns, but they do not tell anyone what to buy, sell, invest in, borrow, or cut from a real budget.

## 🌍 Why This Matters

Finance and fintech teams often review activity by day, week, month, quarter, or year. Before anyone can discuss trends, the program must answer basic questions:

- Which period does each row belong to?
- Is the row inside the report range?
- Are any periods missing?
- Was the date parsed consistently?
- Does the output avoid exposing private transaction descriptions?

| Time-Series Concern | Plain Meaning | Professional Habit |
|---|---|---|
| Observation | One dated record | Keep source date and amount together |
| Period | A calendar bucket such as `2026-03` | Define the bucket before grouping |
| Boundary | The start and end of the report | Reject or flag rows outside the scope |
| Gap | A missing period | Show zero or "no data" intentionally |
| Interpretation | What the report says about the pattern | Describe facts without giving advice |

## 📚 Concept Walkthrough

Dates look simple, but reports fail when code treats them casually. Use ISO date text such as `2026-03-15` because `date.fromisoformat()` can parse it directly and humans can sort it.

| Input Text | Safer Meaning | Risk If Ignored |
|---|---|---|
| `2026-03-01` | First day of March 2026 | None if parsed as ISO |
| `03/01/2026` | Ambiguous in some regions | Could mean March 1 or January 3 |
| `2026-03` | Month only | Cannot identify the original transaction day |
| blank date | Missing evidence | Should fail validation |

## 💻 Code Example

```python
from __future__ import annotations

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


def parse_expense(spent_on: str, category: str, amount: str) -> Expense:
    clean_category = category.strip().casefold()
    if not clean_category:
        raise ValueError("category is required")
    parsed_amount = Decimal(amount).quantize(Decimal("0.01"))
    if parsed_amount < Decimal("0.00"):
        raise ValueError("expense amount must be zero or greater")
    return Expense(
        spent_on=date.fromisoformat(spent_on.strip()),
        category=clean_category,
        amount=parsed_amount,
    )


sample = parse_expense("2026-03-15", " Groceries ", "84.30")
print(sample.month_key, sample.category, sample.amount)
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Accepting many date formats | Ambiguous dates can swap month and day | Require ISO date text |
| Grouping by month name only | `March` appears every year | Use `YYYY-MM` |
| Using negative expenses silently | Refunds and expenses need different meaning | Validate or model them separately |
| Reporting raw descriptions | Notes may contain private details | Summarize categories instead |
| Calling a trend "good" or "bad" | That sounds like advice | Say "increased", "decreased", or "unchanged" |

## 💡 Reminder

Before calculating a trend, make sure every row has a clear date and every date belongs to a clear reporting period.

## 🧼 Clean-Code Lens

- Store parsed dates as `date` objects.
- Store money-like values as `Decimal`.
- Use `YYYY-MM` period keys for monthly reports.
- Keep parsing separate from reporting.
- Reject unclear inputs with specific error messages.
- Avoid advice-like language in generated output.

## 🧪 Practice Tasks

1. Parse a fictional `transportation` expense dated `2026-04-02`.
2. Change the example so blank categories raise a clear error.
3. Write one sentence explaining why `YYYY-MM` is safer than month names.
4. List two private fields that should not appear in a public expense trend report.
5. Add a check that rejects empty date text before parsing.

## ✅ Knowledge Check

1. What is a time series in plain language?
2. Why is `YYYY-MM` useful for monthly finance reports?
3. What could go wrong if a program accepts ambiguous date formats?
4. Why should expense trend reports avoid raw transaction notes?
5. Why should this course describe trends without giving personal financial advice?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: dated observations, explicit periods, ISO date text
  WATCH: privacy, ambiguity, advice boundary
END

PRACTICE
BEGIN
  USE: date.fromisoformat, Decimal, category validation
  REPORT: facts only, no advice claims
END
```

## 🔗 Resources

- [Official Python `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Consumer Financial Protection Bureau: Budgeting and saving](https://www.consumerfinance.gov/consumer-tools/budgeting/)

## 🧭 Takeaways

- Time-series reports depend on clear calendar boundaries.
- ISO date text and `date` objects reduce ambiguity.
- Finance examples should protect privacy and avoid advice-like claims.
