# 01 - Money Mental Models and Finance Safety

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why finance programs need more caution than ordinary calculators.
- Describe the difference between approximate numbers and money-like records.
- Identify privacy, auditability, and correctness risks in simple budget tools.
- Build a small fictional transaction summary with safe boundaries.
- Avoid presenting code output as personal financial advice.

## 🧠 Layman Explanation

Money software is like a cash register with a notebook beside it. The cash register must add correctly, and the notebook must explain how each number appeared.

If a game score is off by a tiny amount, nobody may care. If a rent payment, payroll line, invoice, or account balance is off by one cent, someone has to explain it.

> Mental model: finance code is not just math; it is math plus evidence.

## 🌍 Why This Matters

Python is used in budget tools, reconciliation scripts, reports, risk checks, billing exports, and fintech prototypes. In those jobs, a developer is expected to care about:

- Exact values.
- Clear rounding.
- Traceable inputs.
- Private data.
- Testable calculations.
- Honest limitations.

This month starts with personal-budget-style examples because the concepts are familiar. The engineering habits are the same habits used in professional finance systems.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Habit |
|---|---|---|
| Money-like value | A number people expect to match cents | Store and calculate with `Decimal` rather than casual `float` math |
| Audit trail | A believable explanation of the result | Keep source labels, categories, and calculation steps |
| Rounding policy | The rule for handling fractions of a cent | Write the rule down and use it consistently |
| Privacy boundary | What the program should not reveal | Avoid names, account numbers, raw notes, and secrets in reports |
| Advice boundary | What the program is not allowed to claim | Report facts; do not tell people what financial choice to make |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class BudgetEntry:
    label: str
    kind: str
    category: str
    amount: Decimal


def summarize_entries(entries: list[BudgetEntry]) -> dict[str, Decimal]:
    income = sum((entry.amount for entry in entries if entry.kind == "income"), Decimal("0.00"))
    expenses = sum((entry.amount for entry in entries if entry.kind == "expense"), Decimal("0.00"))
    return {
        "income": income,
        "expenses": expenses,
        "remaining": income - expenses,
    }


if __name__ == "__main__":
    fictional_entries = [
        BudgetEntry("monthly paycheck", "income", "income", Decimal("3200.00")),
        BudgetEntry("rent", "expense", "housing", Decimal("1200.00")),
        BudgetEntry("groceries", "expense", "food", Decimal("410.25")),
    ]
    print(summarize_entries(fictional_entries))
```

The example uses fictional labels and `Decimal` values. It summarizes facts without saying whether the learner should rent a different apartment, change jobs, invest, or make a real financial decision.

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Using `float` for money | Binary floating-point can create surprising cents | Use `Decimal` from text input |
| Rounding whenever convenient | Different steps may produce different totals | Define one policy per calculation |
| Printing raw notes | Notes may contain private details | Summarize categories instead |
| Deleting source context | Results become hard to explain | Keep safe source labels and categories |
| Giving advice from a toy app | Learners may overtrust the output | Describe the report as educational and fictional |

## 💡 Reminder

A budget calculator should help explain numbers. It should not pretend to know a person's full financial life.

## 🧼 Clean-Code Lens

- Keep money values as `Decimal`.
- Store entries in small structured records.
- Use explicit `kind` values such as `income` and `expense`.
- Separate calculation from display.
- Keep private details out of summaries.
- Make every report easy to trace back to safe fixture data.

## 🧪 Practice Tasks

1. Add a fictional `transportation` expense to the example.
2. Add a `savings` expense category and observe how the remaining amount changes.
3. Write one sentence explaining why the program output is not financial advice.
4. List three fields that should not appear in a public budget report.
5. Rename one label to make it clearer without adding private details.

## ✅ Knowledge Check

1. Why do finance programs need auditability as well as arithmetic?
2. What is the main risk of using `float` for money-like values?
3. Why should a beginner budget report avoid raw personal notes?
4. What does a rounding policy protect against?
5. Why should this month use fictional data?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: explanation, source records, review, trust
END

QUESTION 2
BEGIN
  CONSIDER: approximate binary representation, cents, equality surprises
END

QUESTION 3
BEGIN
  CONSIDER: privacy, accidental disclosure, unnecessary details
END

QUESTION 4
BEGIN
  CONSIDER: consistency, repeatability, disputes, edge cases
END

QUESTION 5
BEGIN
  CONSIDER: safe sharing, deterministic examples, no real advice
END
```

## 🔗 Resources

- [Python 3.14 `decimal`](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Consumer Financial Protection Bureau: Learning about budgets](https://www.consumerfinance.gov/consumer-tools/educator-tools/youth-financial-education/teach/activities/learning-about-budgets/)

## 🧭 Takeaways

- Finance code must preserve trust, not just produce a number.
- `Decimal` is the right default for beginner money-like examples.
- Reports should show safe summaries, not private raw details.
- Fictional data keeps practice shareable and ethical.

