# 03 - Rounding Policy and Budget Percentages

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why rounding policy must be explicit in finance code.
- Calculate simple budget percentages with `Decimal`.
- Round displayed percentages without changing stored totals.
- Compare actual spending to a target allocation.
- Avoid overclaiming from simplified budget rules.

## 🧠 Layman Explanation

Rounding is like deciding how to handle crumbs when slicing a cake. If three people split a cake evenly, there may be a tiny leftover crumb. The group needs a rule before anyone argues.

Money code has the same problem. Calculations can produce fractions of a cent or long percentages. The program needs a written rule for how those values are displayed and compared.

> Mental model: rounding is a business decision written in code.

## 🌍 Why This Matters

Budget reports often show percentages: housing as a percent of income, savings as a percent of income, or category totals as a percent of expenses. These percentages are useful, but they can mislead if the tool hides rounding or treats a guideline as a command.

This lesson uses targets as educational comparisons, not advice. A learner can see whether a fictional budget is close to a target without being told what real-life choice to make.

## 📚 Concept Walkthrough

| Concept | Plain Meaning | Coding Rule |
|---|---|---|
| Stored amount | The money value used for totals | Keep as `Decimal` cents |
| Display amount | The value shown to a human | Format after calculation |
| Percentage | Part compared to a whole | Guard against division by zero |
| Target allocation | A learning benchmark | Label it as a comparison, not advice |
| Rounding mode | Tie-breaking rule | Choose and document one mode |

## 💻 Code Example

```python
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP


PERCENT = Decimal("0.1")


def percent_of_income(amount: Decimal, income: Decimal) -> Decimal:
    if income <= Decimal("0.00"):
        raise ValueError("income must be greater than zero")
    return ((amount / income) * Decimal("100")).quantize(PERCENT, rounding=ROUND_HALF_UP)


def compare_to_target(actual_percent: Decimal, target_percent: Decimal) -> str:
    difference = (actual_percent - target_percent).quantize(PERCENT, rounding=ROUND_HALF_UP)
    if difference > Decimal("0.0"):
        return f"{difference}% above target"
    if difference < Decimal("0.0"):
        return f"{abs(difference)}% below target"
    return "on target"


if __name__ == "__main__":
    income = Decimal("3200.00")
    housing = Decimal("1200.00")
    housing_percent = percent_of_income(housing, income)
    print(housing_percent)
    print(compare_to_target(housing_percent, Decimal("35.0")))
```

Notice that percentages are rounded to one decimal place for display. The original income and expense amounts stay as cents.

## ⚠️ Common Mistakes

| Mistake | Problem | Safer Choice |
|---|---|---|
| Rounding every intermediate value | Totals can drift | Store exact cents and round for display |
| Dividing by zero income | Program crashes or lies | Validate the whole before division |
| Treating a target as a rule | Real budgets vary | Present targets as educational comparisons |
| Mixing floats into percentages | Precision surprises return | Keep `Decimal` end to end |
| Hiding the policy | Reviewers cannot verify results | Name constants and mention rounding mode |

## 💡 Reminder

Rounding should be boring, visible, and testable.

## 🧼 Clean-Code Lens

- Use named constants for display precision.
- Validate denominator values before division.
- Keep comparison wording neutral.
- Avoid returning advice-like messages such as "bad" or "good."
- Test exact target, above target, below target, and zero-income paths.

## 🧪 Practice Tasks

1. Change the display precision from one decimal place to two.
2. Add a `food` category and compare it to a fictional `15.0%` target.
3. Add a test case for zero income.
4. Rewrite the comparison labels to be more neutral.
5. Explain why targets should not be hard-coded as universal advice.

## ✅ Knowledge Check

1. Why should rounding be documented in finance code?
2. What does the function do before dividing by income?
3. Why are stored amounts and display percentages different concerns?
4. What is risky about calling a target allocation "correct"?
5. Why does this lesson keep all arithmetic in `Decimal`?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: repeatability, disputes, audit trail, expectations
END

QUESTION 2
BEGIN
  CONSIDER: income greater than zero, ValueError, safe denominator
END

QUESTION 3
BEGIN
  CONSIDER: exact cents, human-readable report, no intermediate drift
END

QUESTION 4
BEGIN
  CONSIDER: context, financial advice boundary, household differences
END

QUESTION 5
BEGIN
  CONSIDER: avoid float approximation, consistent precision model
END
```

## 🔗 Resources

- [Python 3.14 `decimal`](https://docs.python.org/3.14/library/decimal.html)
- [Consumer Financial Protection Bureau: Analyzing budgets](https://www.consumerfinance.gov/consumer-tools/educator-tools/youth-financial-education/teach/activities/analyzing-budgets/)
- [Consumer Financial Protection Bureau: Creating a monthly household budget](https://www.consumerfinance.gov/consumer-tools/educator-tools/youth-financial-education/teach/activities/creating-monthly-household-budget/)

## 🧭 Takeaways

- Rounding is a policy, not a random formatting detail.
- Percentages need denominator checks.
- Educational targets should be labeled carefully.
- Neutral wording improves trust in financial reports.

