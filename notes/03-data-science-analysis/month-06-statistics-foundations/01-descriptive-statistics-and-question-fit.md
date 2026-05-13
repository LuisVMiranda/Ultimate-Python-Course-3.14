# Descriptive Statistics And Question Fit

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain descriptive statistics in everyday language.
- Choose mean, median, minimum, maximum, and counts based on the question.
- Build a small summary report from realistic analyst data.
- Identify when a summary is technically correct but misleading.
- Keep statistical language clear and safe for business readers.

## 🧠 Layman Explanation

Descriptive statistics are the dashboard gauges of a dataset. They do not tell the whole story, but they give you a first reading: how many records you have, what a typical value looks like, and whether the values seem small, large, or uneven.

If a shop owner asks, "How much do customers usually spend?", one number may not be enough. The average can be pulled upward by a few unusually large purchases. The median can show the middle customer more honestly. The count tells whether the summary is based on enough observations to take seriously.

> Key mental model: a statistic is an answer to a question, not a decoration for a report.

## 🌍 Why This Matters

Analysts often send summary numbers to managers, product teams, finance teams, or clients. A careless average can lead to poor staffing, bad forecasts, or false confidence. A professional analyst explains what the statistic answers and what it does not answer.

This lesson uses support-plan purchase data. The rows are synthetic and public-safe, but the habits transfer to sales, product usage, operations, healthcare reporting, finance dashboards, and customer support analytics.

## 📚 Concept Walkthrough

| Statistic | Plain Meaning | Good Use | Watch Out |
|---|---|---|---|
| Count | How many values exist | Sample size and completeness | Missing rows can hide real activity |
| Mean | Arithmetic average | Balanced numeric data | Outliers can pull it away from typical behavior |
| Median | Middle value after sorting | Skewed spending or response times | It hides total volume |
| Minimum and maximum | Smallest and largest values | Range checks and impossible values | One extreme value may be an error |
| Mode | Most common value | Categories and repeated choices | Numeric data may have no useful mode |

Descriptive statistics do not prove why something happened. They describe what is present in the data after collection, cleaning, and filtering.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from statistics import StatisticsError, fmean, median, multimode


PURCHASES = [
    {"plan": "Starter", "region": "North", "amount": 19.0},
    {"plan": "Starter", "region": "North", "amount": 21.0},
    {"plan": "Pro", "region": "South", "amount": 49.0},
    {"plan": "Pro", "region": "South", "amount": 51.0},
    {"plan": "Enterprise", "region": "West", "amount": 299.0},
    {"plan": "Starter", "region": "West", "amount": 18.0},
]


@dataclass(frozen=True)
class Summary:
    count: int
    mean: float
    median: float
    minimum: float
    maximum: float
    common_plans: tuple[str, ...]
    warning: str | None


def summarize_purchases(rows: list[dict[str, object]]) -> Summary:
    if not rows:
        raise ValueError("At least one purchase row is required.")

    amounts: list[float] = []
    plans: list[str] = []
    for row in rows:
        amount = float(row["amount"])
        if amount < 0:
            raise ValueError("Purchase amounts cannot be negative.")
        amounts.append(amount)
        plans.append(str(row["plan"]))

    average = fmean(amounts)
    middle = median(amounts)
    warning = None
    if average > middle * 1.5:
        warning = "Mean is much higher than median; check skew or premium purchases."

    return Summary(
        count=len(amounts),
        mean=round(average, 2),
        median=round(middle, 2),
        minimum=min(amounts),
        maximum=max(amounts),
        common_plans=tuple(multimode(plans)),
        warning=warning,
    )


def explain_summary(summary: Summary) -> str:
    parts = [
        f"Reviewed {summary.count} purchases.",
        f"Mean purchase amount is ${summary.mean:.2f}.",
        f"Median purchase amount is ${summary.median:.2f}.",
        f"Observed range is ${summary.minimum:.2f} to ${summary.maximum:.2f}.",
        f"Most common plan value(s): {', '.join(summary.common_plans)}.",
    ]
    if summary.warning:
        parts.append(f"Caveat: {summary.warning}")
    return " ".join(parts)


if __name__ == "__main__":
    report = summarize_purchases(PURCHASES)
    print(explain_summary(report))
```

This example separates calculation from explanation. That makes the summary easier to test, review, and reuse in a notebook or report.

## 📊 Mean Versus Median Judgment

| Situation | Better First Statistic | Reason |
|---|---|---|
| Most values are close together | Mean | It uses every value and stays representative |
| A few values are extremely high | Median | It resists outlier pull |
| You care about total revenue | Sum plus count | Typical value alone is incomplete |
| You compare service levels | Median plus high percentile | Customers feel delays in the tail |

## ⚠️ Common Mistakes

- Reporting an average without the count.
- Calling the mean "typical" when the data is heavily skewed.
- Ignoring missing or filtered-out rows.
- Mixing currencies, units, or time windows in one summary.
- Treating descriptive statistics as proof that a change caused an outcome.

## 💡 Reminder

Before calculating, write the question in plain English. Then choose the statistic that actually answers it.

## 🧼 Clean-Code Lens

- Validate required values before summarizing.
- Keep calculation functions separate from narrative functions.
- Return structured results instead of loose dictionaries when the shape is stable.
- Round only at the reporting boundary, not during intermediate calculation.
- Add warnings when a statistic may be misunderstood.

## 🧪 Practice Tasks

1. Add a `total_amount` field to the summary.
2. Add a warning when the purchase count is below 10.
3. Group the purchases by region and summarize each region.
4. Add a check that rejects missing `plan` values.
5. Rewrite the explanation for a nontechnical manager.

## ✅ Knowledge Check

1. Why is a count important beside a mean or median?
2. What can make the mean misleading?
3. Why does this lesson separate `summarize_purchases()` from `explain_summary()`?
4. What kind of question is descriptive statistics unable to prove?
5. Why should rounding happen near the reporting boundary?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: sample size, skew, separation, causation limit, precision
  WATCH: average without context, overclaiming
END

PRACTICE
BEGIN
  ADD: total, low-count warning, group loop, validation, plain-language note
  KEEP: pointer-level explanation, no private rows
END
```

## 🔗 Resources

- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [pandas essential basic functionality guide](https://pandas.pydata.org/pandas-docs/stable/user_guide/basics.html)
- [pandas `DataFrame.groupby` documentation](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.groupby.html)

## 🧭 Takeaways

- Descriptive statistics summarize what is present in the data.
- Mean, median, count, range, and mode answer different questions.
- Professional summaries include caveats when a number may be misunderstood.
