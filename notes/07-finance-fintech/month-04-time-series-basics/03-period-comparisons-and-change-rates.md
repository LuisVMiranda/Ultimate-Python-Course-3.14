# 03 - Period Comparisons and Change Rates

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Compare one monthly total to a previous monthly total.
- Calculate absolute change and percentage change with `Decimal`.
- Handle zero baselines without misleading output.
- Label trend observations carefully.
- Avoid turning a report comparison into financial advice.

## 🧠 Layman Explanation

A period comparison asks, "How different is this month from the last month?" If groceries were `300.00` last month and `345.00` this month, the absolute change is `45.00`.

The percentage change asks how large that change is compared with the earlier month. But if the earlier month is zero, a percentage change does not make sense.

> Key mental model: a change rate is a comparison, not a verdict.

## 🌍 Why This Matters

Expense reports often highlight increases and decreases. That can be useful, but careless wording can mislead people. A report can say "transportation increased by 20%" without saying whether that increase is good, bad, avoidable, necessary, or financially wise.

| Comparison | Meaning | Safer Report Language |
|---|---|---|
| Absolute change | Current minus previous | `groceries increased by 45.00` |
| Percentage change | Change relative to previous | `15.00% higher than previous period` |
| Zero baseline | Previous period is zero | `percentage change unavailable` |
| No previous period | First report month | `comparison not available` |

## 📚 Concept Walkthrough

Use exact decimal values and return a structured result. The display layer can decide how to phrase the observation.

| Field | Example | Why It Helps |
|---|---|---|
| `previous` | `300.00` | Shows the baseline |
| `current` | `345.00` | Shows the period being compared |
| `absolute_change` | `45.00` | Easy to verify |
| `percent_change` | `15.00` | Optional when baseline is not zero |
| `direction` | `increase` | Neutral label |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

MONEY_PLACES = Decimal("0.01")
PERCENT_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class PeriodComparison:
    previous: Decimal
    current: Decimal
    absolute_change: Decimal
    percent_change: Decimal | None
    direction: str


def compare_periods(previous: Decimal, current: Decimal) -> PeriodComparison:
    change = (current - previous).quantize(MONEY_PLACES)
    if change > Decimal("0.00"):
        direction = "increase"
    elif change < Decimal("0.00"):
        direction = "decrease"
    else:
        direction = "unchanged"

    percent: Decimal | None
    if previous == Decimal("0.00"):
        percent = None
    else:
        percent = ((change / previous) * Decimal("100")).quantize(PERCENT_PLACES, rounding=ROUND_HALF_UP)

    return PeriodComparison(
        previous=previous,
        current=current,
        absolute_change=change,
        percent_change=percent,
        direction=direction,
    )


comparison = compare_periods(Decimal("300.00"), Decimal("345.00"))
print(comparison.direction, comparison.absolute_change, comparison.percent_change)
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Dividing by zero | Crashes or nonsense output | Return `None` for unavailable percentage |
| Calling an increase "bad" | May be advice or judgment | Use neutral trend labels |
| Rounding at random steps | Different outputs can disagree | Define percentage precision |
| Comparing missing periods | The baseline is unknown | Mark comparison unavailable |
| Hiding the absolute change | Percent alone can exaggerate | Show both absolute and percentage change |

## 💡 Reminder

Percent change is useful only when the baseline is meaningful and nonzero.

## 🧼 Clean-Code Lens

- Return a data object for comparison results.
- Use `None` for unavailable percentage changes.
- Quantize money and percentage outputs intentionally.
- Keep trend labels neutral.
- Do not mix comparison math with personal recommendations.

## 🧪 Practice Tasks

1. Compare `Decimal("120.00")` to `Decimal("90.00")`.
2. Compare `Decimal("0.00")` to `Decimal("25.00")` and inspect `percent_change`.
3. Add a display function that prints `percentage unavailable` when the value is `None`.
4. Write one sentence explaining why a decrease is not automatically "good."
5. Add a test idea for unchanged values.

## ✅ Knowledge Check

1. What is the difference between absolute change and percentage change?
2. Why is percentage change unavailable when the previous value is zero?
3. Why should trend labels stay neutral in educational finance tools?
4. What does `None` communicate in this example?
5. Why should a report show the absolute change as well as the percentage change?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: current minus previous, zero baseline, neutral language
  WATCH: percent-only exaggeration, no-advice boundary
END

PRACTICE
BEGIN
  TRY: decrease, zero baseline, unchanged periods
  FORMAT: unavailable percentages explicitly
END
```

## 🔗 Resources

- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Official Python `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Consumer Financial Protection Bureau: Budgeting](https://www.consumerfinance.gov/consumer-tools/budgeting/)

## 🧭 Takeaways

- Change rates compare two periods; they do not explain the whole story.
- Zero baselines need explicit handling.
- Neutral language keeps reports factual and safer.
