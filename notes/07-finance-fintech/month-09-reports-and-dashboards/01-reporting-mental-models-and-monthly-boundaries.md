# Reporting Mental Models and Monthly Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between raw transactions, metrics, reports, and dashboard views.
- Build a small monthly summary from fictional transaction rows.
- Use `Decimal` for money-like values in reports.
- Identify date, category, and privacy boundaries before a report is generated.

## 🧠 Layman Explanation

A financial report is like a clean monthly summary page built from a messy box of receipts. The receipts are the raw data. The totals, category sums, and counts are metrics. The finished page is the report. A dashboard is the quick view that helps someone scan the report without reading every line.

> Key mental model: a dashboard should summarize evidence, not replace the evidence.

In finance and fintech work, reports can influence real decisions. That means the code must be boring in the best way: explicit dates, clear rounding rules, traceable calculations, and no hidden guesswork.

## 🌍 Why This Matters

Finance teams, operations analysts, founders, and auditors often need monthly views:

| Need | Example | Engineering Risk |
|---|---|---|
| Monthly total | "How much was spent in April?" | Wrong date boundary changes the answer. |
| Category breakdown | "Which categories changed?" | Inconsistent labels split one category into many. |
| Review summary | "What needs attention?" | A dashboard may overstate weak signals. |
| Export | "Can this be shared?" | Reports may leak account details or private descriptions. |

The job-ready habit is to decide the report boundary before writing calculations. For this course, every example uses fictional local data and produces educational summaries only.

## 📚 Concept Walkthrough

| Concept | Meaning | Practical Use |
|---|---|---|
| Raw record | One imported transaction row | Kept as input evidence |
| Metric | A calculated value | Total income, total expense, net flow |
| Report | A stable output document | JSON or HTML monthly report |
| Dashboard | A scan-friendly view | Cards, tables, warnings, and trend labels |
| Boundary | The rule for inclusion | Month, date range, account, or category |

Reports should not silently repair broken data. If a date is invalid or an amount is not parseable, the report should fail with a useful error or record the issue in a controlled validation report.

## 💻 Code Example

This example groups fictional rows into one monthly summary. It intentionally keeps parsing, filtering, and calculation in separate functions.

```python
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True)
class Transaction:
    posted_on: date
    category: str
    amount: Decimal


def parse_money(raw: str) -> Decimal:
    try:
        return Decimal(raw).quantize(Decimal("0.01"))
    except InvalidOperation as exc:
        raise ValueError(f"Invalid money value: {raw!r}") from exc


def parse_transaction(row: dict[str, str]) -> Transaction:
    return Transaction(
        posted_on=date.fromisoformat(row["posted_on"]),
        category=row["category"].strip().title(),
        amount=parse_money(row["amount"]),
    )


def is_in_month(transaction: Transaction, year: int, month: int) -> bool:
    return transaction.posted_on.year == year and transaction.posted_on.month == month


def summarize_month(rows: list[dict[str, str]], year: int, month: int) -> dict[str, Decimal]:
    income = Decimal("0.00")
    expenses = Decimal("0.00")

    for row in rows:
        transaction = parse_transaction(row)
        if not is_in_month(transaction, year, month):
            continue
        if transaction.amount >= 0:
            income += transaction.amount
        else:
            expenses += abs(transaction.amount)

    return {
        "income": income.quantize(Decimal("0.01")),
        "expenses": expenses.quantize(Decimal("0.01")),
        "net": (income - expenses).quantize(Decimal("0.01")),
    }


fictional_rows = [
    {"posted_on": "2026-04-01", "category": "salary", "amount": "3200.00"},
    {"posted_on": "2026-04-03", "category": "rent", "amount": "-1250.00"},
    {"posted_on": "2026-04-08", "category": "groceries", "amount": "-182.45"},
    {"posted_on": "2026-05-01", "category": "salary", "amount": "3200.00"},
]

summary = summarize_month(fictional_rows, 2026, 4)
print(summary)
```

The result is a small metric dictionary. A later lesson will turn this into a stable report schema.

## ⚠️ Common Mistakes

- Using `float` for money-like values, which can introduce binary rounding surprises.
- Mixing records from multiple months because the date boundary is unclear.
- Treating a dashboard label like "high expense" as financial advice instead of a review prompt.
- Exporting detailed descriptions when a summary would be enough.
- Letting category casing create duplicate categories such as `Rent`, `rent`, and `RENT`.

## 💡 Reminder

Define the reporting boundary first: the period, the inputs, the metrics, and the sensitive fields that should stay out of shared output.

## 🧼 Clean-Code Lens

- Keep parsing separate from calculation.
- Store money-like values as `Decimal` created from strings.
- Normalize categories once at the input boundary.
- Return plain data structures that can be tested before formatting.
- Fail early on invalid values instead of hiding them in the report.

## 🧪 Practice Tasks

1. Add a `transaction_count` metric to the monthly summary.
2. Add a category total dictionary that groups expenses by normalized category.
3. Modify the example so refunds are counted separately from income.
4. Add a validation rule that rejects blank categories.

## ✅ Knowledge Check

1. What is the difference between a raw record and a metric?
2. Why should financial report examples use `Decimal` instead of `float`?
3. What bug can happen if the month boundary is not explicit?
4. Why should dashboard labels be treated as review prompts?
5. Which part of the example is responsible for normalizing categories?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: record versus calculated summary
  CONSIDER: Decimal from string, fixed cents, quantize
  WATCH: wrong month, duplicated category labels, privacy leakage
  REMEMBER: dashboard signal is not financial advice
END

PRACTICE
BEGIN
  ADD: counter near included transaction branch
  GROUP: category -> Decimal total
  SEPARATE: positive refunds from recurring income if policy requires it
  VALIDATE: stripped category before title-case normalization
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: decimal](https://docs.python.org/3.14/library/decimal.html)
- [Official Python 3.14 documentation: datetime](https://docs.python.org/3.14/library/datetime.html)
- [Official Python 3.14 tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)

## 🧭 Takeaways

- Reports are built from records, metrics, boundaries, and presentation choices.
- Monthly finance summaries need explicit date and money rules.
- Dashboard output should summarize evidence without pretending to make decisions.
