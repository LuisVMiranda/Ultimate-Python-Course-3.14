# Time Trends With Line Charts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use line charts for ordered time-based metrics.
- Convert month labels into reliable datetime values.
- Fill missing time periods before interpreting trends.
- Add trend caveats to avoid cherry-picked stories.
- Save a reproducible chart from a clean pandas summary.

## 🧠 Layman Explanation

A line chart is like connecting dots on a calendar. It shows how a number moves from one time period to the next.

Line charts work because time has an order. January comes before February, and February comes before March. That order is the reason the connecting line makes sense.

> Key mental model: a line chart tells a time story; missing or cherry-picked dates can change the story.

## 🌍 Why This Matters

Analysts often need to explain whether revenue, tickets, signups, costs, or response times are improving. A good line chart shows the full window, uses consistent intervals, and marks missing periods. A weak line chart can turn a normal fluctuation into a false emergency.

This lesson uses monthly data because month-level reporting is common in entry-level analyst work.

## 📚 Concept Walkthrough

| Step | Purpose | Risk If Skipped |
|---|---|---|
| Parse dates | Sort by real time | Alphabetical month order |
| Group by period | Create one metric per month | Duplicate or noisy rows |
| Fill missing periods | Keep gaps visible | False smooth trends |
| Label axes | Explain time window and units | Ambiguous chart |
| Add caveat | Explain gaps or filters | Overconfident narrative |

## 💻 Code Example

```python
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ORDERS = pd.DataFrame(
    [
        {"order_month": "2026-01", "order_total": 120.00},
        {"order_month": "2026-01", "order_total": 89.99},
        {"order_month": "2026-02", "order_total": 64.25},
        {"order_month": "2026-04", "order_total": 75.00},
        {"order_month": "2026-04", "order_total": 140.00},
    ]
)


def monthly_revenue(orders: pd.DataFrame) -> pd.DataFrame:
    required = {"order_month", "order_total"}
    missing = required.difference(orders.columns)
    if missing:
        raise ValueError(f"Missing order columns: {sorted(missing)}")

    data = orders.copy()
    data["period"] = pd.to_datetime(data["order_month"], format="%Y-%m", errors="raise")
    data["order_total"] = pd.to_numeric(data["order_total"], errors="raise")

    grouped = (
        data.groupby("period", as_index=True)
        .agg(revenue=("order_total", "sum"))
        .sort_index()
    )

    full_index = pd.date_range(grouped.index.min(), grouped.index.max(), freq="MS")
    complete = grouped.reindex(full_index, fill_value=0)
    complete.index.name = "period"
    return complete.reset_index()


def save_monthly_revenue_chart(summary: pd.DataFrame, output_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(summary["period"], summary["revenue"], marker="o", color="#2F855A")
    ax.set_title("Monthly Revenue Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (USD)")
    ax.grid(alpha=0.25)
    ax.text(
        0.01,
        -0.24,
        "Caveat: missing months are filled with 0 to keep gaps visible.",
        transform=ax.transAxes,
        fontsize=9,
    )
    fig.autofmt_xdate()
    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=140)
    plt.close(fig)


trend = monthly_revenue(ORDERS)
save_monthly_revenue_chart(trend, Path("chart_output/monthly_revenue.png"))
print(trend.to_string(index=False))
```

March is missing from the raw input, so the summary includes March with zero revenue. That does not always mean the business had no revenue. It means the available data has no March rows, and the caveat must explain that boundary.

## 📈 Trend Review Questions

| Review Question | Why It Matters |
|---|---|
| Is time parsed as a date? | Prevents wrong order |
| Is the interval consistent? | Prevents uneven spacing confusion |
| Are missing periods visible? | Prevents false continuity |
| Is the full window shown? | Reduces cherry-picking |
| Is the metric clearly defined? | Prevents vague trend claims |

## ⚠️ Common Mistakes

- Sorting month strings alphabetically when formats are inconsistent.
- Dropping missing months and pretending the line is continuous.
- Showing only the best-looking time window.
- Mixing daily, weekly, and monthly rows in one line.
- Claiming a trend from too few points.

## 💡 Reminder

Line charts need ordered time and honest gaps.

## 🧼 Clean-Code Lens

- Parse time columns with explicit formats.
- Separate grouping from plotting.
- Return a reusable summary table.
- Add caveats for missing periods and filters.
- Close figures after saving.

## 🧪 Practice Tasks

1. Modify the code to count orders instead of summing revenue.
2. Add a `month_label` column formatted as `YYYY-MM`.
3. Write a function that raises an error when dates are outside the expected year.
4. Add a second line for returned orders.
5. Explain why March appears in the output even though it is missing from input rows.

## ✅ Knowledge Check

1. Why are line charts appropriate for time data?
2. What problem can missing months create?
3. Why should date parsing use an explicit format?
4. What is cherry-picking in a trend chart?
5. Why should trend code return a summary table before plotting?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: ordered time, parsed dates, full window, missing periods
  WATCH: cherry-picked date range, mixed grain, false continuity
END

PRACTICE
BEGIN
  GROUP: by parsed period
  REINDEX: full monthly range
  CAVEAT: data gap meaning
END
```

## 🔗 Resources

- [Python 3.14 date and time documentation](https://docs.python.org/3.14/library/datetime.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [pandas API reference: `to_datetime`](https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html)
- [pandas User Guide: Time series/date functionality](https://pandas.pydata.org/docs/user_guide/timeseries.html)
- [Matplotlib quick start guide](https://matplotlib.org/stable/users/explain/quick_start.html)

## 🧭 Takeaways

- Line charts are for ordered time stories.
- Missing periods must be visible or clearly explained.
- Trend claims need enough context to be fair.
