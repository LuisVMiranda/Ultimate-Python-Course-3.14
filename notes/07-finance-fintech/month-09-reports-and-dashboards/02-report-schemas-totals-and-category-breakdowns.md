# Report Schemas, Totals, and Category Breakdowns

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a simple report schema for monthly finance summaries.
- Calculate category totals with stable `Decimal` formatting.
- Serialize report output to JSON-friendly data.
- Explain why reports need predictable field names.

## 🧠 Layman Explanation

A report schema is the shape of the report. It is like a blank form with named boxes: month, income, expenses, net flow, categories, and warnings. If the boxes keep moving or changing names, the person or program reading the report cannot trust it.

> Key mental model: a report schema is a promise about what the output will look like.

In professional fintech systems, a report may be read by humans, tests, dashboards, other scripts, or auditors. Stable fields make the report easier to compare over time.

## 🌍 Why This Matters

Monthly reports often become inputs to other workflows:

| Consumer | What It Needs | Schema Habit |
|---|---|---|
| Human reviewer | Clear totals and labels | Human-readable names |
| Test suite | Deterministic values | Stable keys and sorted output |
| Dashboard | Compact metric blocks | Predictable field types |
| Audit review | Traceability | Source period and generated timestamp |

If a report uses `net` one month and `net_flow` the next month, automation breaks. If amounts sometimes appear as numbers and sometimes as strings, downstream code must guess.

## 📚 Concept Walkthrough

| Field | Type | Reason |
|---|---|---|
| `period` | string | Identifies the month, such as `2026-04` |
| `currency` | string | Prevents mixing currencies silently |
| `income` | string decimal | Keeps exact presentation in JSON |
| `expenses` | string decimal | Avoids binary float conversion |
| `net_flow` | string decimal | Shows income minus expenses |
| `category_expenses` | object | Helps dashboard breakdowns |
| `record_count` | integer | Supports completeness checks |

JSON does not have a native `Decimal` type. For educational financial reports, representing money-like values as strings is safer than converting them to floats.

## 💻 Code Example

This example builds a schema-friendly monthly report from fictional rows.

```python
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import date
from decimal import Decimal, InvalidOperation
from json import dumps


CENT = Decimal("0.01")


@dataclass(frozen=True)
class Transaction:
    posted_on: date
    category: str
    amount: Decimal


@dataclass(frozen=True)
class MonthlyReport:
    period: str
    currency: str
    income: str
    expenses: str
    net_flow: str
    category_expenses: dict[str, str]
    record_count: int


def money(raw: str) -> Decimal:
    try:
        return Decimal(raw).quantize(CENT)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid amount: {raw!r}") from exc


def transaction_from_row(row: dict[str, str]) -> Transaction:
    category = row["category"].strip().title()
    if not category:
        raise ValueError("Category is required.")
    return Transaction(
        posted_on=date.fromisoformat(row["posted_on"]),
        category=category,
        amount=money(row["amount"]),
    )


def format_money(value: Decimal) -> str:
    return str(value.quantize(CENT))


def build_report(rows: list[dict[str, str]], year: int, month: int, currency: str) -> MonthlyReport:
    income = Decimal("0.00")
    expenses = Decimal("0.00")
    category_expenses: dict[str, Decimal] = {}
    record_count = 0

    for row in rows:
        transaction = transaction_from_row(row)
        if (transaction.posted_on.year, transaction.posted_on.month) != (year, month):
            continue
        record_count += 1
        if transaction.amount >= 0:
            income += transaction.amount
        else:
            expense = abs(transaction.amount)
            expenses += expense
            category_expenses[transaction.category] = category_expenses.get(transaction.category, Decimal("0.00")) + expense

    formatted_categories = {
        category: format_money(total)
        for category, total in sorted(category_expenses.items())
    }
    return MonthlyReport(
        period=f"{year:04d}-{month:02d}",
        currency=currency.upper(),
        income=format_money(income),
        expenses=format_money(expenses),
        net_flow=format_money(income - expenses),
        category_expenses=formatted_categories,
        record_count=record_count,
    )


fictional_rows = [
    {"posted_on": "2026-04-01", "category": "salary", "amount": "3200.00"},
    {"posted_on": "2026-04-02", "category": "rent", "amount": "-1250.00"},
    {"posted_on": "2026-04-03", "category": "groceries", "amount": "-92.10"},
    {"posted_on": "2026-04-04", "category": "groceries", "amount": "-37.25"},
]

report = build_report(fictional_rows, 2026, 4, "usd")
print(dumps(asdict(report), indent=2, sort_keys=True))
```

The report stores formatted money strings because JSON cannot preserve `Decimal` directly without custom handling.

## ⚠️ Common Mistakes

- Serializing `Decimal` by converting it to `float`.
- Leaving category order random, which makes reports harder to diff.
- Omitting `currency`, then accidentally comparing values from different currencies.
- Changing field names without updating tests and downstream consumers.
- Reporting all transaction descriptions when category totals would answer the question.

## 💡 Reminder

Reports are easier to trust when their field names, value types, and sorting rules stay stable.

## 🧼 Clean-Code Lens

- Use dataclasses for small report records when the schema is known.
- Keep formatting in one helper, such as `format_money`.
- Sort categories before serialization.
- Include counts or metadata that help reviewers spot incomplete input.
- Keep private descriptions out of summary reports unless there is a clear need.

## 🧪 Practice Tasks

1. Add an `expense_ratio` field that stores expenses divided by income as a string percentage.
2. Add a `warnings` list for empty reports or negative net flow.
3. Add a `source_name` metadata field without exposing a full local file path.
4. Add a test fixture where two differently cased categories merge into one title-cased category.

## ✅ Knowledge Check

1. Why is a report schema a promise?
2. Why does the example store money values as strings in JSON?
3. What role does `record_count` play in a report?
4. Why are categories sorted before serialization?
5. What could go wrong if `currency` is missing?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: stable keys, stable types, downstream readers
  CONSIDER: JSON has no native Decimal type
  WATCH: incomplete inputs, mixed currencies, nondeterministic ordering
END

PRACTICE
BEGIN
  ADD: derived field after income and expenses
  WARN: no records, expenses greater than income
  MINIMIZE: file name only, not full path
  TEST: rent, Rent, RENT should become one category
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: decimal](https://docs.python.org/3.14/library/decimal.html)

## 🧭 Takeaways

- A report schema should be stable enough for people and programs to trust.
- JSON reports should avoid accidental money conversion to `float`.
- Category breakdowns become more useful when sorting, naming, and currency rules are explicit.
