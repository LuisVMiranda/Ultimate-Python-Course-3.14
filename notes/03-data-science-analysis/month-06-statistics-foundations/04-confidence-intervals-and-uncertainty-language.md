# Confidence Intervals And Uncertainty Language

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain uncertainty without pretending statistics are magic.
- Calculate a simple confidence interval for a mean.
- Use `math.isclose()` and tests for approximate numeric checks.
- Write cautious language around estimates.
- Identify when a confidence interval is being overinterpreted.

## 🧠 Layman Explanation

An estimate is like measuring a room with a tape measure while standing in the doorway. You can get close, but there is still uncertainty. A confidence interval gives a reasonable range around the estimate, based on the sample and assumptions.

For example, if average delivery time is estimated at 32 minutes with an interval from 29 to 35 minutes, the honest message is not "delivery always takes 29 to 35 minutes." The message is closer to "our sample supports an average somewhere around this range, if the sample is representative."

> Key mental model: uncertainty language protects readers from treating an estimate like a fact carved in stone.

## 🌍 Why This Matters

Managers often want one number. Professional analysts provide the number plus uncertainty, especially when sample sizes are small, variation is large, or decisions are expensive.

This lesson uses a simple normal-approximation interval for teaching. In real statistical work, the exact method depends on the metric, sample design, distribution, and domain. The goal here is to build careful habits before reaching for specialized packages.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Estimate | Best value from the sample | Sample average delivery time |
| Standard error | Estimated uncertainty of the estimate | Smaller when sample is larger |
| Confidence interval | Estimate plus/minus margin | Range for communicating uncertainty |
| Confidence level | Long-run method property | Often 95%, but not a guarantee for one result |
| Assumption | Condition behind the method | Representative sample, reasonable variation |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from math import sqrt
from statistics import fmean, stdev


DELIVERY_MINUTES = [28, 31, 35, 30, 33, 29, 37, 32, 34, 30]


@dataclass(frozen=True)
class MeanInterval:
    count: int
    mean: float
    standard_error: float
    lower: float
    upper: float
    caveat: str


def estimate_mean_interval(values: list[float], z_value: float = 1.96) -> MeanInterval:
    if len(values) < 2:
        raise ValueError("At least two values are required for this interval.")
    clean_values = [float(value) for value in values]
    if any(value < 0 for value in clean_values):
        raise ValueError("Durations cannot be negative.")

    average = fmean(clean_values)
    sample_stdev = stdev(clean_values)
    standard_error = sample_stdev / sqrt(len(clean_values))
    margin = z_value * standard_error
    return MeanInterval(
        count=len(clean_values),
        mean=round(average, 2),
        standard_error=round(standard_error, 3),
        lower=round(average - margin, 2),
        upper=round(average + margin, 2),
        caveat="Approximate interval; interpret with sampling and distribution assumptions.",
    )


def explain_interval(interval: MeanInterval) -> str:
    return (
        f"The sample average is {interval.mean:.2f} minutes across {interval.count} deliveries. "
        f"Using a simple 95% normal approximation, the estimated mean is roughly between "
        f"{interval.lower:.2f} and {interval.upper:.2f} minutes. Caveat: {interval.caveat}"
    )


if __name__ == "__main__":
    result = estimate_mean_interval(DELIVERY_MINUTES)
    print(explain_interval(result))
```

The code uses the sample standard deviation because the full population variation is unknown. The interval narrows when the sample grows or variation shrinks.

## 🧾 Careful Language Patterns

| Risky Wording | Better Wording |
|---|---|
| "The true average is in this interval." | "This method estimates the average in this range." |
| "We proved delivery improved." | "The sample suggests an improvement under these assumptions." |
| "95% of deliveries are in this range." | "This interval is about the estimated mean, not individual deliveries." |
| "The result is certain." | "The result has uncertainty and should be monitored." |

## ⚠️ Common Mistakes

- Explaining a confidence interval as a guarantee.
- Using interval math on dirty or biased samples.
- Ignoring small sample sizes.
- Confusing a range of individual values with uncertainty around a mean.
- Hiding assumptions from stakeholders.

## 💡 Reminder

An interval is not a promise. It is a disciplined way to communicate uncertainty.

## 🧼 Clean-Code Lens

- Validate minimum sample size and impossible values.
- Keep the `z_value` explicit so assumptions are visible.
- Return the caveat with the result.
- Use tests with tolerance for floating-point results.
- Avoid hard-coding a conclusion into the calculation function.

## 🧪 Practice Tasks

1. Add a warning when `count` is below 30.
2. Add a `confidence_level` label beside the `z_value`.
3. Write a test using `math.isclose()` for `standard_error`.
4. Create an explanation for a high-variation sample.
5. Compare intervals for 10 values and 40 values.

## ✅ Knowledge Check

1. What is a confidence interval trying to communicate?
2. Why does a larger sample often reduce standard error?
3. Why is the interval in this lesson approximate?
4. What is wrong with saying "95% of individual values are inside this interval"?
5. Why should caveats be returned with the calculated result?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: uncertainty, sample size, assumptions, mean vs individuals, caveat
  WATCH: guarantee wording
END

PRACTICE
BEGIN
  ADD: low-count warning, label, tolerance test, high-variation explanation, sample-size comparison
END
```

## 🔗 Resources

- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [Python 3.14 `math` documentation](https://docs.python.org/3.14/library/math.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [pandas essential basic functionality guide](https://pandas.pydata.org/pandas-docs/stable/user_guide/basics.html)

## 🧭 Takeaways

- Confidence intervals help communicate uncertainty around estimates.
- The method depends on assumptions and sample quality.
- Careful wording is part of statistical professionalism.
