# A/B Tests, Effect Size, And Practical Significance

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain an A/B test in plain English.
- Calculate conversion rates, absolute lift, and relative lift.
- Separate statistical signal from practical business impact.
- Identify common A/B test failure modes.
- Write privacy-aware experiment summaries.

## 🧠 Layman Explanation

An A/B test compares two versions of something. Version A might be the current onboarding page, and Version B might be a new page. Some users see A, others see B, and the team compares outcomes like signup completion.

The dangerous part is interpretation. A tiny difference can look exciting when the sample is huge but not matter to the business. A large-looking difference can be noise when the sample is tiny. A professional analyst checks both statistical evidence and practical impact.

> Key mental model: an A/B test result is not just "winner or loser"; it is evidence plus cost, risk, and context.

## 🌍 Why This Matters

Product teams use experiments to decide what to ship. Marketing teams test landing pages. Data teams evaluate onboarding, pricing, support flows, and notification timing. Bad experiment interpretation can ship harmful changes or reject useful ones.

This lesson uses aggregate counts only. Public analysis should not expose user-level event logs, email addresses, IP addresses, session IDs, or experiment assignment records.

## 📚 Concept Walkthrough

| Metric | Meaning | Example |
|---|---|---|
| Conversion rate | Conversions divided by visitors | 120 / 1000 = 12% |
| Absolute lift | B rate minus A rate | 13% - 12% = 1 point |
| Relative lift | Absolute lift divided by A rate | 1 / 12 = 8.3% |
| Practical significance | Whether the change matters enough | Revenue, risk, cost, support impact |
| Guardrail metric | A metric that should not get worse | Refunds, errors, complaints |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ExperimentGroup:
    name: str
    visitors: int
    conversions: int


@dataclass(frozen=True)
class LiftReport:
    baseline_rate: float
    variant_rate: float
    absolute_lift: float
    relative_lift: float
    practical_note: str


def validate_group(group: ExperimentGroup) -> None:
    if group.visitors <= 0:
        raise ValueError(f"{group.name} visitors must be positive.")
    if group.conversions < 0:
        raise ValueError(f"{group.name} conversions cannot be negative.")
    if group.conversions > group.visitors:
        raise ValueError(f"{group.name} conversions cannot exceed visitors.")


def conversion_rate(group: ExperimentGroup) -> float:
    validate_group(group)
    return group.conversions / group.visitors


def compare_lift(
    baseline: ExperimentGroup,
    variant: ExperimentGroup,
    minimum_practical_lift: float = 0.01,
) -> LiftReport:
    baseline_rate = conversion_rate(baseline)
    variant_rate = conversion_rate(variant)
    absolute_lift = variant_rate - baseline_rate
    relative_lift = absolute_lift / baseline_rate if baseline_rate else 0.0

    if abs(absolute_lift) < minimum_practical_lift:
        note = "Observed lift is below the practical threshold."
    elif absolute_lift > 0:
        note = "Variant may be practically useful if guardrail metrics are healthy."
    else:
        note = "Variant underperformed the baseline by the practical threshold."

    return LiftReport(
        baseline_rate=round(baseline_rate, 4),
        variant_rate=round(variant_rate, 4),
        absolute_lift=round(absolute_lift, 4),
        relative_lift=round(relative_lift, 4),
        practical_note=note,
    )


if __name__ == "__main__":
    current = ExperimentGroup("A-current", visitors=1200, conversions=144)
    new_flow = ExperimentGroup("B-new-flow", visitors=1180, conversions=158)
    print(compare_lift(current, new_flow))
```

This code intentionally starts with effect size before p-values. If the lift is too small to matter, a "statistically significant" result may still not be worth shipping.

## 🧾 Interpretation Checklist

| Question | Why It Matters |
|---|---|
| Were users assigned fairly? | Prevents selection bias |
| Is the sample large enough? | Reduces noise |
| Is the effect practically meaningful? | Connects math to decisions |
| Did guardrails worsen? | Avoids shipping harmful changes |
| Was the test stopped early? | Prevents winner-chasing |

## ⚠️ Common Mistakes

- Declaring a winner from a tiny sample.
- Reporting relative lift without absolute lift.
- Ignoring guardrail metrics like complaints or refunds.
- Peeking every hour and stopping at the first exciting result.
- Publishing user-level experiment logs in a portfolio project.

## 💡 Reminder

Always report the base rate. "A 20% lift" can mean very different things depending on whether the rate moved from 1% to 1.2% or from 40% to 48%.

## 🧼 Clean-Code Lens

- Validate counts before calculating rates.
- Keep aggregate experiment data separate from user-level logs.
- Make the practical threshold explicit.
- Return both absolute and relative lift.
- Add guardrail notes before recommending a decision.

## 🧪 Practice Tasks

1. Add refund counts as a guardrail metric.
2. Add a warning when either group has fewer than 100 visitors.
3. Format rates as percentages in a separate display function.
4. Add a test where conversions exceed visitors.
5. Write a decision note for a variant with positive lift but worse complaints.

## ✅ Knowledge Check

1. What is the difference between absolute lift and relative lift?
2. Why can a statistically detectable result still be practically weak?
3. Why should guardrail metrics be reviewed?
4. What is risky about stopping an experiment early?
5. Why should public summaries use aggregate counts instead of user-level logs?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: rate difference, threshold, harm checks, peeking, privacy
  WATCH: relative-only reporting
END

PRACTICE
BEGIN
  ADD: guardrail fields, low-sample warning, formatter, invalid-count test, cautious decision note
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `math` documentation](https://docs.python.org/3.14/library/math.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [pandas `DataFrame.groupby` documentation](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.groupby.html)

## 🧭 Takeaways

- A/B tests compare outcomes between controlled variants.
- Effect size and practical impact should be explained before recommendations.
- Aggregate, privacy-safe experiment summaries are safer for portfolios and stakeholders.
