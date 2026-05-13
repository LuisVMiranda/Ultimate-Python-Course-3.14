# Variation, Spread, And Outliers

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain spread and variation in beginner-friendly language.
- Calculate range, standard deviation, and quartile-based summaries.
- Detect potential outliers without automatically deleting them.
- Explain why two datasets can have the same average but different risk.
- Review code for safe numeric validation and clear caveats.

## 🧠 Layman Explanation

Variation is how much values move around. If two delivery teams both average 30 minutes, one team may be consistently near 30 while the other swings between 5 and 90. The average is the same, but the customer experience is not.

Spread measurements help you describe that movement. Range shows the full distance from low to high. Standard deviation gives a common "typical distance from the average" idea. Quartiles split sorted data into chunks so you can see where the middle half sits.

> Key mental model: the average tells you the center; spread tells you how much trust to place in that center.

## 🌍 Why This Matters

Operations analysts, support managers, marketing teams, and product teams care about consistency. A slow average can be bad, but unpredictable service can be worse. Outliers also matter because they may represent fraud, bugs, VIP behavior, broken sensors, or real edge cases.

A professional analyst does not delete outliers just because they are inconvenient. They label them, investigate them, and explain how they affect the conclusion.

## 📚 Concept Walkthrough

| Idea | Meaning | Professional Use |
|---|---|---|
| Range | Maximum minus minimum | Quick view of full observed spread |
| Standard deviation | Typical distance from the mean | Compare consistency across groups |
| Quartiles | Cut points of sorted data | Understand middle and outer portions |
| IQR | Q3 minus Q1 | Spread of the middle half |
| Outlier flag | Value worth review | Investigate before excluding |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from statistics import fmean, median, quantiles, stdev


RESPONSE_MINUTES = [22, 25, 27, 29, 30, 31, 34, 38, 90]


@dataclass(frozen=True)
class SpreadReport:
    count: int
    mean: float
    median: float
    minimum: float
    maximum: float
    standard_deviation: float
    q1: float
    q3: float
    iqr: float
    outliers: tuple[float, ...]


def validate_numbers(values: list[float]) -> None:
    if len(values) < 2:
        raise ValueError("At least two numeric values are required.")
    if any(value < 0 for value in values):
        raise ValueError("Durations cannot be negative.")


def summarize_spread(values: list[float]) -> SpreadReport:
    validate_numbers(values)
    ordered = sorted(float(value) for value in values)
    q1, _, q3 = quantiles(ordered, n=4, method="inclusive")
    iqr = q3 - q1
    low_fence = q1 - 1.5 * iqr
    high_fence = q3 + 1.5 * iqr
    flagged = tuple(value for value in ordered if value < low_fence or value > high_fence)

    return SpreadReport(
        count=len(ordered),
        mean=round(fmean(ordered), 2),
        median=round(median(ordered), 2),
        minimum=ordered[0],
        maximum=ordered[-1],
        standard_deviation=round(stdev(ordered), 2),
        q1=round(q1, 2),
        q3=round(q3, 2),
        iqr=round(iqr, 2),
        outliers=flagged,
    )


def explain_spread(report: SpreadReport) -> str:
    message = (
        f"{report.count} response times range from {report.minimum:.0f} to "
        f"{report.maximum:.0f} minutes. The median is {report.median:.0f} minutes, "
        f"and the standard deviation is {report.standard_deviation:.2f} minutes."
    )
    if report.outliers:
        message += f" Review flagged values before excluding them: {report.outliers}."
    return message


if __name__ == "__main__":
    spread = summarize_spread(RESPONSE_MINUTES)
    print(explain_spread(spread))
```

The IQR rule is a review tool, not a deletion command. The 90-minute response may be a data-entry error, a real outage, or an important service failure.

## 📊 Two Teams, Same Average

| Team | Response Times | Average | Spread Story |
|---|---|---:|---|
| Stable | 28, 29, 30, 31, 32 | 30 | Predictable service |
| Volatile | 5, 10, 30, 45, 60 | 30 | Some customers waited much longer |

Both teams average 30 minutes. Only one feels reliable.

## ⚠️ Common Mistakes

- Deleting outliers before understanding them.
- Reporting standard deviation with only one observation.
- Comparing spread between groups measured in different units.
- Hiding the maximum when the maximum represents customer pain.
- Treating an outlier rule as a universal truth.

## 💡 Reminder

Outliers are questions. They are not automatically trash.

## 🧼 Clean-Code Lens

- Validate numeric values and minimum count.
- Name outlier rules clearly so readers know the method.
- Return flagged values separately from cleaned values.
- Keep investigation decisions outside the calculation function.
- Use tests for empty, one-row, negative, and extreme-value inputs.

## 🧪 Practice Tasks

1. Add a `range_width` field to `SpreadReport`.
2. Add a function that compares spread between two teams.
3. Add a warning when `standard_deviation` is larger than the median.
4. Write a test for a negative duration.
5. Create a short explanation for a manager deciding whether to hire more support staff.

## ✅ Knowledge Check

1. What does spread tell you that the average does not?
2. Why is an outlier flag different from deleting an outlier?
3. What does IQR measure?
4. Why should a standard deviation not be calculated from one value?
5. How can two groups with the same mean still create different user experiences?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: consistency, review flag, middle-half spread, minimum count, volatility
  WATCH: automatic deletion, same-average trap
END

PRACTICE
BEGIN
  ADD: range field, comparison helper, warning, validation test, manager summary
END
```

## 🔗 Resources

- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [Python 3.14 `math` documentation](https://docs.python.org/3.14/library/math.html)
- [pandas essential basic functionality guide](https://pandas.pydata.org/pandas-docs/stable/user_guide/basics.html)
- [pandas `DataFrame.groupby` documentation](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.groupby.html)

## 🧭 Takeaways

- Spread explains consistency, risk, and user experience.
- Outlier rules should trigger review, not automatic removal.
- A professional summary explains both center and variation.
