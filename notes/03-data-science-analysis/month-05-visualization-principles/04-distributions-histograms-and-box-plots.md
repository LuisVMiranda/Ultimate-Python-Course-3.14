# Distributions, Histograms, And Box Plots

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a distribution shows.
- Use histograms to show how values are spread.
- Use box plots to compare spread across groups.
- Avoid hiding outliers behind a single average.
- Add sample-size and privacy caveats to distribution charts.

## 🧠 Layman Explanation

An average is one number. A distribution is the shape behind that number.

Imagine two support teams both have an average response time of 30 minutes. One team might answer almost every ticket in 30 minutes. Another might answer most tickets in 5 minutes but leave a few customers waiting for hours. The average alone hides that difference.

> Key mental model: distributions show the spread, not only the center.

## 🌍 Why This Matters

Data science and analyst jobs often involve explaining whether a process is consistent, risky, or unfair. Response times, order totals, delivery delays, salaries, grades, and model errors all need distribution thinking.

Histograms and box plots help you see skew, outliers, and segment differences before writing a conclusion.

## 📚 Concept Walkthrough

| Chart | Best For | Watch For |
|---|---|---|
| Histogram | Overall shape of one numeric variable | Bin choices change the look |
| Box plot | Comparing spread across groups | Small samples can mislead |
| Average line | Showing a reference point | Can hide skew |
| Outlier marker | Highlighting unusual values | Needs real-world context |

## 💻 Code Example

```python
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


TICKETS = pd.DataFrame(
    [
        {"plan": "Starter", "response_minutes": 12},
        {"plan": "Starter", "response_minutes": 18},
        {"plan": "Starter", "response_minutes": 44},
        {"plan": "Starter", "response_minutes": 95},
        {"plan": "Pro", "response_minutes": 8},
        {"plan": "Pro", "response_minutes": 10},
        {"plan": "Pro", "response_minutes": 11},
        {"plan": "Pro", "response_minutes": 28},
        {"plan": "Enterprise", "response_minutes": 6},
        {"plan": "Enterprise", "response_minutes": 7},
    ]
)


def clean_response_times(tickets: pd.DataFrame, minimum_group_size: int = 3) -> pd.DataFrame:
    required = {"plan", "response_minutes"}
    missing = required.difference(tickets.columns)
    if missing:
        raise ValueError(f"Missing ticket columns: {sorted(missing)}")

    data = tickets.copy()
    data["response_minutes"] = pd.to_numeric(data["response_minutes"], errors="raise")
    if (data["response_minutes"] < 0).any():
        raise ValueError("Response minutes cannot be negative.")

    counts = data["plan"].value_counts()
    safe_plans = counts.loc[counts >= minimum_group_size].index
    return data.loc[data["plan"].isin(safe_plans)].copy()


def save_response_distribution_charts(tickets: pd.DataFrame, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(tickets["response_minutes"], bins=5, color="#805AD5", edgecolor="white")
    ax.set_title("Support Response Time Distribution")
    ax.set_xlabel("Response minutes")
    ax.set_ylabel("Ticket count")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_dir / "response_histogram.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    tickets.boxplot(column="response_minutes", by="plan", ax=ax)
    ax.set_title("Response Time Spread by Plan")
    ax.set_xlabel("Plan")
    ax.set_ylabel("Response minutes")
    fig.suptitle("")
    fig.tight_layout()
    fig.savefig(output_dir / "response_boxplot.png", dpi=140)
    plt.close(fig)


safe_tickets = clean_response_times(TICKETS)
save_response_distribution_charts(safe_tickets, Path("chart_output"))
print(safe_tickets.groupby("plan")["response_minutes"].describe().to_string())
```

The Enterprise plan is suppressed because it has only two rows. In a real report, tiny groups can be unstable and may expose sensitive behavior.

## 📦 Distribution Review Questions

| Review Question | Why It Matters |
|---|---|
| What is the sample size? | Small samples are fragile |
| Are outliers real or data errors? | Outliers need context |
| Are bins documented? | Histograms depend on bins |
| Are groups large enough? | Protects privacy and stability |
| Is the average misleading? | Skew can hide service risk |

## ⚠️ Common Mistakes

- Reporting only the average when the distribution is skewed.
- Treating every outlier as an error without context.
- Comparing box plots for groups with very different sample sizes.
- Choosing histogram bins that hide important clusters.
- Publishing tiny group distributions that could identify people.

## 💡 Reminder

Use distribution charts when the spread matters as much as the typical value.

## 🧼 Clean-Code Lens

- Validate numeric columns before plotting.
- Reject impossible negative durations.
- Suppress groups that are too small for public reporting.
- Save separate chart files with clear names.
- Include summary statistics beside distribution charts.

## 🧪 Practice Tasks

1. Add a median line to the histogram.
2. Change the example to analyze delivery delays.
3. Write a warning when the maximum value is more than three times the median.
4. Compare the histogram with and without the largest outlier.
5. Explain why Enterprise was excluded from the box plot.

## ✅ Knowledge Check

1. What does a distribution show that an average does not?
2. When is a histogram useful?
3. When is a box plot useful?
4. Why can tiny groups be unsafe or misleading?
5. Why should outliers be reviewed before removal?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: spread, skew, outliers, bins, group size
  WATCH: average-only claims, tiny groups, unexplained removal
END

PRACTICE
BEGIN
  VALIDATE: numeric nonnegative values
  COMPARE: full data vs reviewed outlier view
  DOCUMENT: sample size and caveats
END
```

## 🔗 Resources

- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [Python 3.14 exceptions tutorial](https://docs.python.org/3.14/tutorial/errors.html)
- [pandas API reference: `DataFrame.hist`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.hist.html)
- [pandas API reference: `DataFrame.boxplot`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.boxplot.html)
- [Matplotlib pyplot tutorial](https://matplotlib.org/stable/tutorials/pyplot.html)

## 🧭 Takeaways

- Distributions reveal spread, skew, and outliers.
- Histograms show shape; box plots compare spread across groups.
- Distribution charts need sample-size, privacy, and outlier caveats.
