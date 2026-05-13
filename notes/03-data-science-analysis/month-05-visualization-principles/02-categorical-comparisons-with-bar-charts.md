# Categorical Comparisons With Bar Charts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use bar charts for comparing categories.
- Prepare grouped pandas data before plotting.
- Sort categories so the comparison is easy to read.
- Label axes, titles, units, and caveats.
- Suppress or group categories that create privacy risk.

## 🧠 Layman Explanation

A bar chart is like lining up containers so you can compare how full they are. Each bar represents a category, and the height or length represents a number.

Use a bar chart when the labels are separate groups: regions, product categories, support channels, plan types, or issue types.

> Key mental model: bar charts compare separate buckets; the reader should not need to guess what each bucket means.

## 🌍 Why This Matters

Business reporting often starts with category comparisons: revenue by region, tickets by priority, sales by channel, or refunds by product line. A clear bar chart can reveal where attention is needed. A weak bar chart can hide scale, exaggerate differences, or expose private groups.

Professional analysts prepare the table first, then plot from that table. This keeps the chart reproducible and reviewable.

## 📚 Concept Walkthrough

| Step | Purpose | Good Habit |
|---|---|---|
| Group rows | Create one metric per category | Use clear aggregation names |
| Filter unsafe groups | Avoid tiny or private segments | Suppress groups under a threshold |
| Sort values | Make comparison quick | Sort descending for rankings |
| Plot bars | Show category differences | Use labels and units |
| Save output | Make the result reproducible | Save to a controlled path |

## 💻 Code Example

```python
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ORDERS = pd.DataFrame(
    [
        {"region": "North", "order_total": 120.00, "order_id": "O1001"},
        {"region": "North", "order_total": 89.99, "order_id": "O1002"},
        {"region": "West", "order_total": 64.25, "order_id": "O1003"},
        {"region": "South", "order_total": 75.00, "order_id": "O1004"},
        {"region": "South", "order_total": 140.00, "order_id": "O1005"},
        {"region": "East", "order_total": 38.00, "order_id": "O1006"},
    ]
)


def revenue_by_region(orders: pd.DataFrame, minimum_orders: int = 2) -> pd.DataFrame:
    required = {"region", "order_total", "order_id"}
    missing = required.difference(orders.columns)
    if missing:
        raise ValueError(f"Missing order columns: {sorted(missing)}")

    summary = (
        orders.groupby("region", as_index=False)
        .agg(order_count=("order_id", "count"), revenue=("order_total", "sum"))
        .sort_values("revenue", ascending=False)
    )
    safe_summary = summary.loc[summary["order_count"] >= minimum_orders].copy()
    return safe_summary


def save_region_revenue_chart(summary: pd.DataFrame, output_path: Path) -> None:
    if summary.empty:
        raise ValueError("No categories meet the minimum reporting threshold.")

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(summary["region"], summary["revenue"], color="#4C78A8")
    ax.set_title("Revenue by Region")
    ax.set_xlabel("Region")
    ax.set_ylabel("Revenue (USD)")
    ax.grid(axis="y", alpha=0.25)
    ax.text(
        0.01,
        -0.22,
        "Caveat: regions with fewer than 2 orders are suppressed.",
        transform=ax.transAxes,
        fontsize=9,
    )
    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=140)
    plt.close(fig)


chart_data = revenue_by_region(ORDERS)
save_region_revenue_chart(chart_data, Path("chart_output/region_revenue.png"))
print(chart_data.to_string(index=False))
```

This code suppresses the East region because it has only one order. In real work, the threshold should come from your privacy and reporting policy, not from convenience.

## 📊 Bar Chart Review Questions

| Review Question | Why It Matters |
|---|---|
| Are bars sorted intentionally? | Helps comparison |
| Are units shown? | Prevents vague numbers |
| Is the axis baseline honest? | Avoids exaggerated differences |
| Are tiny groups handled? | Reduces privacy and stability risk |
| Is the source table reproducible? | Makes the chart auditable |

## ⚠️ Common Mistakes

- Plotting raw rows instead of grouped category summaries.
- Leaving categories unsorted when ranking matters.
- Cropping the y-axis to exaggerate small differences.
- Publishing small groups that can identify people or reveal sensitive behavior.
- Using color for every bar when one neutral color would be clearer.

## 💡 Reminder

For category comparisons, build the grouped table first and the bar chart second.

## 🧼 Clean-Code Lens

- Keep `revenue_by_region()` separate from `save_region_revenue_chart()`.
- Validate required columns before grouping.
- Use a reporting threshold for small groups.
- Save charts to a predictable output folder.
- Close Matplotlib figures after saving so scripts do not leak resources.

## 🧪 Practice Tasks

1. Change the example to compare revenue by product category.
2. Add a column named `average_order_value` to the grouped table.
3. Create a horizontal bar chart for long category names.
4. Write a caveat explaining why small groups were suppressed.
5. Add a check that rejects negative order totals before plotting.

## ✅ Knowledge Check

1. What kind of question does a bar chart answer well?
2. Why should grouped data be prepared before plotting?
3. What privacy risk can small categories create?
4. Why should most bar charts start at zero?
5. What should happen if no category meets the reporting threshold?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: categories, grouped table, units, threshold, zero baseline
  WATCH: tiny groups, unsorted bars, missing labels
END

PRACTICE
BEGIN
  VALIDATE: columns, nonnegative totals, minimum count
  PLOT: grouped summary only
END
```

## 🔗 Resources

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 exceptions tutorial](https://docs.python.org/3.14/tutorial/errors.html)
- [pandas User Guide: Group by split-apply-combine](https://pandas.pydata.org/docs/user_guide/groupby.html)
- [pandas API reference: `DataFrame.plot.bar`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.plot.bar.html)
- [Matplotlib pyplot tutorial](https://matplotlib.org/stable/tutorials/pyplot.html)

## 🧭 Takeaways

- Bar charts compare separate categories.
- Sorting, units, and thresholds make category charts easier to trust.
- Privacy-aware reporting matters even when the dataset is synthetic.
