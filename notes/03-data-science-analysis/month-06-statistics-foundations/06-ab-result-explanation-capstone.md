# A/B Result Explanation Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a complete A/B result explanation from aggregate experiment counts.
- Validate experiment data before calculating rates.
- Calculate lift, confidence interval, and an approximate p-value.
- Write cautious language around uncertainty, causation, and business impact.
- Test the analysis pipeline with `unittest`.

## 🧠 Layman Explanation

This capstone turns experiment counts into a professional explanation. The goal is not to memorize a formula. The goal is to produce a result that another person can read, challenge, and use carefully.

You will compare a current onboarding flow against a new onboarding flow. The output should say what changed, how big the change appears, how uncertain the estimate is, whether the result clears a practical threshold, and what must be checked before shipping.

> Key mental model: an experiment report should help a team decide what to do next, not just announce a winner.

## 🌍 Why This Matters

Entry-level analysts are often asked to summarize experiments, campaign tests, support workflow changes, and product changes. Employers look for people who can avoid common traps: unvalidated counts, relative-only lift, privacy leaks, p-value worship, and confident claims from weak data.

This capstone uses aggregate synthetic data. It deliberately avoids user IDs, emails, IP addresses, device fingerprints, and raw event streams.

## 📚 Concept Walkthrough

| Capstone Part | Purpose | Professional Habit |
|---|---|---|
| Validation | Reject impossible counts | Conversions cannot exceed visitors |
| Rates | Normalize group size | Compare conversion percentages, not raw conversions only |
| Lift | Measure effect size | Report absolute and relative change |
| Interval | Show uncertainty | Avoid fake precision |
| p-value approximation | Estimate signal strength | Treat as one input, not the whole decision |
| Recommendation | Translate to action | Include practical threshold and guardrails |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from math import erf, isclose, sqrt
import unittest


@dataclass(frozen=True)
class ExperimentGroup:
    label: str
    visitors: int
    conversions: int
    complaints: int


@dataclass(frozen=True)
class ExperimentResult:
    baseline_rate: float
    variant_rate: float
    absolute_lift: float
    relative_lift: float
    ci_lower: float
    ci_upper: float
    z_score: float
    p_value: float
    recommendation: str
    caveats: tuple[str, ...]


def validate_group(group: ExperimentGroup) -> None:
    if not group.label.strip():
        raise ValueError("Group label cannot be blank.")
    if group.visitors <= 0:
        raise ValueError(f"{group.label} visitors must be positive.")
    if group.conversions < 0 or group.complaints < 0:
        raise ValueError(f"{group.label} counts cannot be negative.")
    if group.conversions > group.visitors:
        raise ValueError(f"{group.label} conversions cannot exceed visitors.")
    if group.complaints > group.visitors:
        raise ValueError(f"{group.label} complaints cannot exceed visitors.")


def rate(successes: int, total: int) -> float:
    if total <= 0:
        raise ValueError("Total must be positive.")
    if successes < 0 or successes > total:
        raise ValueError("Successes must be between 0 and total.")
    return successes / total


def normal_two_sided_p_value(z_score: float) -> float:
    # Normal CDF from erf: CDF(z) = 0.5 * (1 + erf(z / sqrt(2))).
    cdf = 0.5 * (1.0 + erf(abs(z_score) / sqrt(2.0)))
    return 2.0 * (1.0 - cdf)


def compare_experiment(
    baseline: ExperimentGroup,
    variant: ExperimentGroup,
    minimum_practical_lift: float = 0.01,
    z_value: float = 1.96,
) -> ExperimentResult:
    validate_group(baseline)
    validate_group(variant)

    baseline_rate = rate(baseline.conversions, baseline.visitors)
    variant_rate = rate(variant.conversions, variant.visitors)
    absolute_lift = variant_rate - baseline_rate
    relative_lift = absolute_lift / baseline_rate if baseline_rate else 0.0

    variance = (
        baseline_rate * (1.0 - baseline_rate) / baseline.visitors
        + variant_rate * (1.0 - variant_rate) / variant.visitors
    )
    standard_error = sqrt(variance)
    if standard_error == 0:
        z_score = 0.0
        p_value = 1.0
    else:
        z_score = absolute_lift / standard_error
        p_value = normal_two_sided_p_value(z_score)

    ci_lower = absolute_lift - z_value * standard_error
    ci_upper = absolute_lift + z_value * standard_error

    caveats: list[str] = [
        "Approximate two-proportion comparison for teaching purposes.",
        "Check assignment quality, stopping rules, and guardrail metrics before shipping.",
        "Use aggregate counts only in public reporting.",
    ]
    if baseline.visitors < 100 or variant.visitors < 100:
        caveats.append("One or both groups have small sample sizes.")

    baseline_complaint_rate = rate(baseline.complaints, baseline.visitors)
    variant_complaint_rate = rate(variant.complaints, variant.visitors)
    complaint_increase = variant_complaint_rate - baseline_complaint_rate

    if absolute_lift < minimum_practical_lift:
        recommendation = "Do not ship yet: observed lift is below the practical threshold."
    elif ci_lower <= 0:
        recommendation = "Do not ship yet: interval still includes no improvement."
    elif complaint_increase > 0.005:
        recommendation = "Investigate before shipping: conversion improved but complaints increased."
    else:
        recommendation = "Candidate to ship gradually while monitoring guardrails."

    return ExperimentResult(
        baseline_rate=round(baseline_rate, 4),
        variant_rate=round(variant_rate, 4),
        absolute_lift=round(absolute_lift, 4),
        relative_lift=round(relative_lift, 4),
        ci_lower=round(ci_lower, 4),
        ci_upper=round(ci_upper, 4),
        z_score=round(z_score, 3),
        p_value=round(p_value, 4),
        recommendation=recommendation,
        caveats=tuple(caveats),
    )


def format_percent(value: float) -> str:
    return f"{value * 100:.2f}%"


def explain_result(result: ExperimentResult) -> str:
    return (
        f"Baseline conversion was {format_percent(result.baseline_rate)} and variant conversion was "
        f"{format_percent(result.variant_rate)}. The absolute lift was "
        f"{format_percent(result.absolute_lift)}, with an approximate 95% interval from "
        f"{format_percent(result.ci_lower)} to {format_percent(result.ci_upper)}. "
        f"Relative lift was {format_percent(result.relative_lift)}. Approximate p-value: "
        f"{result.p_value:.4f}. Recommendation: {result.recommendation} "
        f"Caveats: {' '.join(result.caveats)}"
    )


class ExperimentAnalysisTests(unittest.TestCase):
    def test_experiment_calculates_lift_and_recommendation(self) -> None:
        baseline = ExperimentGroup("A-current", visitors=5000, conversions=500, complaints=20)
        variant = ExperimentGroup("B-new", visitors=5100, conversions=612, complaints=19)

        result = compare_experiment(baseline, variant)

        self.assertTrue(isclose(result.baseline_rate, 0.10, abs_tol=0.0001))
        self.assertTrue(result.absolute_lift > 0.019)
        self.assertGreater(result.ci_lower, 0)
        self.assertIn("Candidate to ship gradually", result.recommendation)

    def test_experiment_rejects_impossible_counts(self) -> None:
        baseline = ExperimentGroup("A-current", visitors=100, conversions=120, complaints=0)
        variant = ExperimentGroup("B-new", visitors=100, conversions=20, complaints=0)

        with self.assertRaises(ValueError):
            compare_experiment(baseline, variant)

    def test_complaint_guardrail_blocks_fast_ship(self) -> None:
        baseline = ExperimentGroup("A-current", visitors=5000, conversions=500, complaints=10)
        variant = ExperimentGroup("B-new", visitors=5100, conversions=620, complaints=90)

        result = compare_experiment(baseline, variant)

        self.assertIn("Investigate before shipping", result.recommendation)

    def test_public_explanation_uses_aggregate_language(self) -> None:
        baseline = ExperimentGroup("A-current", visitors=5000, conversions=500, complaints=20)
        variant = ExperimentGroup("B-new", visitors=5100, conversions=612, complaints=19)

        explanation = explain_result(compare_experiment(baseline, variant))

        self.assertNotIn("@", explanation)
        self.assertNotIn("user_id", explanation.lower())
        self.assertIn("aggregate counts", explanation)


if __name__ == "__main__":
    unittest.main()
```

The approximation is intentionally transparent. A job-ready analyst should know when an example is simplified and what must be checked before making a real product decision.

## 🧾 Result Explanation Checklist

| Review Question | Why It Matters |
|---|---|
| Are the input counts valid? | Prevents impossible rates |
| Are both rates reported? | Keeps base rates visible |
| Is absolute lift included? | Shows practical size |
| Is uncertainty included? | Prevents overconfidence |
| Are guardrails reviewed? | Protects users and the business |
| Are privacy boundaries respected? | Keeps the report safe to share |

## ⚠️ Common Mistakes

- Saying "B won" without rates, lift, uncertainty, or guardrails.
- Reporting only relative lift because it sounds larger.
- Treating an approximate p-value as a product decision by itself.
- Ignoring complaints, refunds, support tickets, or performance regressions.
- Including user-level event details in a public portfolio report.

## 💡 Reminder

Your recommendation should be more careful than your calculation. Shipping a product change requires context, not just math.

## 🧼 Clean-Code Lens

- Keep validation, math, formatting, and explanation in separate functions.
- Make practical thresholds explicit.
- Use aggregate counts for public examples.
- Include tests for invalid data, numeric expectations, guardrails, and privacy wording.
- Keep comments focused on non-obvious formulas.

## 🧪 Practice Tasks

1. Add a `revenue_per_conversion` input and estimate practical dollar impact.
2. Add a warning when either conversion rate is below 1%.
3. Add a `planned_duration_days` field and warn about early stopping.
4. Export the final explanation to Markdown.
5. Add a test for a result where the interval crosses zero.

## ✅ Knowledge Check

1. Why does the capstone validate counts before calculating rates?
2. What is the difference between statistical evidence and a shipping recommendation?
3. Why does the explanation include both absolute and relative lift?
4. What does it mean when the confidence interval includes zero?
5. Why are aggregate counts safer than user-level logs for public reporting?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: impossible data, decision context, lift types, no-improvement interval, privacy
  WATCH: p-value-only recommendation
END

PRACTICE
BEGIN
  ADD: revenue impact, low-rate warning, duration caveat, markdown output, crossing-zero test
  KEEP: aggregate-only public report
END
```

## 🔗 Resources

- [Python 3.14 `math` documentation](https://docs.python.org/3.14/library/math.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [pandas `DataFrame.groupby` documentation](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.groupby.html)

## 🧭 Takeaways

- A/B explanations should include rates, lift, uncertainty, caveats, and guardrails.
- Practical significance and statistical signal are related but not identical.
- Tested, aggregate-only reports are safer and more credible for portfolio work.
