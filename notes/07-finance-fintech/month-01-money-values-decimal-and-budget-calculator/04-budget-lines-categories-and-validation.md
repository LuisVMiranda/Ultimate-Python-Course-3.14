# 04 - Budget Lines, Categories, and Validation

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Model budget lines with `dataclasses`.
- Validate income and expense categories against an allowlist.
- Keep calculation logic separate from raw input records.
- Reject private or unsupported fields in beginner fixtures.
- Produce category totals from safe fictional data.

## 🧠 Layman Explanation

A budget line is like one row on a simple worksheet: what happened, whether it was income or expense, what category it belongs to, and how much it was.

The row should be boring and predictable. If every row uses different category names or stores private account details, the calculator becomes harder to trust and harder to share.

> Mental model: a good budget line is a clean receipt summary, not a full bank record.

## 🌍 Why This Matters

Financial programs often receive messy input: inconsistent labels, missing categories, extra private fields, and negative numbers that mean different things in different systems. Professional tools define a data contract before calculating.

This lesson builds a small contract for Month 01. Later months will handle ledgers, imports, reconciliation, and richer transaction models.

## 📚 Concept Walkthrough

| Field | Allowed Example | Reason |
|---|---|---|
| `kind` | `income`, `expense` | Keeps totals easy to explain |
| `category` | `housing`, `food`, `transportation` | Supports category summaries |
| `amount` | `1200.00` | Money-like value after parsing |
| `label` | `rent` | Safe human context |
| Private fields | Not allowed | Avoid account numbers and raw bank notes |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


ALLOWED_KINDS = {"income", "expense"}
ALLOWED_CATEGORIES = {"income", "housing", "food", "transportation", "savings", "utilities", "other"}


@dataclass(frozen=True)
class BudgetLine:
    label: str
    kind: str
    category: str
    amount: Decimal


def validate_budget_line(line: BudgetLine) -> list[str]:
    issues: list[str] = []
    if not line.label.strip():
        issues.append("label is required")
    if line.kind not in ALLOWED_KINDS:
        issues.append("kind must be income or expense")
    if line.category not in ALLOWED_CATEGORIES:
        issues.append("category is not supported")
    if line.amount < Decimal("0.00"):
        issues.append("amount cannot be negative in this beginner budget model")
    if line.kind == "income" and line.category != "income":
        issues.append("income lines must use the income category")
    return issues


def category_totals(lines: list[BudgetLine]) -> dict[str, Decimal]:
    totals: dict[str, Decimal] = {}
    for line in lines:
        if validate_budget_line(line):
            continue
        if line.kind == "expense":
            totals[line.category] = totals.get(line.category, Decimal("0.00")) + line.amount
    return totals


if __name__ == "__main__":
    lines = [
        BudgetLine("paycheck", "income", "income", Decimal("3200.00")),
        BudgetLine("rent", "expense", "housing", Decimal("1200.00")),
        BudgetLine("bus pass", "expense", "transportation", Decimal("80.00")),
    ]
    print(category_totals(lines))
```

Invalid rows are skipped in this small category summary. In a production workflow, the program should usually collect validation errors and fail the report until someone fixes the source data.

## ⚠️ Common Mistakes

- Letting category names vary freely, such as `Food`, `food`, and `groceries-food`.
- Treating negative expenses as refunds before the model supports refunds.
- Storing account numbers in beginner examples.
- Printing validation errors without telling the caller which line failed.
- Combining file loading, validation, calculation, and reporting in one large function.

## 💡 Reminder

Validation is not bureaucracy. It is how finance code earns the right to calculate.

## 🧼 Clean-Code Lens

- Define allowed values near the model.
- Return issue lists so the caller can decide how to display them.
- Keep models small and immutable when possible.
- Add richer transaction behavior later instead of guessing now.
- Prefer category allowlists over free-form category math.

## 🧪 Practice Tasks

1. Add `health` to the allowed categories.
2. Add a validation rule that rejects labels longer than 60 characters.
3. Create one invalid line and print its validation issues.
4. Change `category_totals()` so it returns both totals and skipped issue counts.
5. Explain why private bank fields are unnecessary for this month.

## ✅ Knowledge Check

1. What is the purpose of an allowed category list?
2. Why does the beginner model reject negative amounts?
3. Why should validation return issues instead of immediately printing?
4. What category must an income line use in this lesson?
5. Why should this budget line model avoid account numbers?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: consistency, reporting, typo prevention, review
END

QUESTION 2
BEGIN
  CONSIDER: refunds later, simple model, no ambiguous signs
END

QUESTION 3
BEGIN
  CONSIDER: separation of concerns, testing, caller display choice
END

QUESTION 4
BEGIN
  CONSIDER: income category, simple totals, clear contract
END

QUESTION 5
BEGIN
  CONSIDER: privacy, data minimization, shareable fixture
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `decimal`](https://docs.python.org/3.14/library/decimal.html)
- [Consumer Financial Protection Bureau: Budgeting for needs and wants](https://www.consumerfinance.gov/consumer-tools/educator-tools/youth-financial-education/teach/activities/budgeting-needs-and-wants/)

## 🧭 Takeaways

- Budget data needs a contract before it needs a report.
- Allowlists prevent small spelling differences from becoming calculation bugs.
- Privacy-aware examples avoid unnecessary raw financial details.
- Validation keeps later calculations honest.

