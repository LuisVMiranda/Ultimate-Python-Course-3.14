# Grouping, Aggregation, And Business Metrics

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain `groupby` as split, calculate, and recombine.
- Build grouped metrics with counts, sums, averages, and rates.
- Use named aggregations to create readable report columns.
- Add quality checks around grouped business metrics.
- Avoid misleading small-group or private-identifier summaries.

## 🧠 Layman Explanation

Grouping is like sorting receipts into piles before adding them up. Put all North-region receipts in one pile, all South-region receipts in another pile, and then calculate totals for each pile.

Pandas calls this split-apply-combine: split rows into groups, apply calculations, and combine the results into a new table.

> Key mental model: a grouped metric is only trustworthy when the group definition is trustworthy.

## 🌍 Why This Matters

Most analysis questions are grouped questions: revenue by region, returns by category, orders by month, support tickets by priority, or conversion rate by channel. These numbers influence staffing, purchasing, marketing, and leadership decisions.

Professional analysts include guardrails. They define the numerator and denominator, check row counts, label units, and warn when a group is too small to interpret safely.

## 📚 Concept Walkthrough

| Metric Type | Plain Meaning | Example |
|---|---|---|
| Count | How many rows or events | Number of orders |
| Sum | Total amount | Revenue by category |
| Mean | Average value | Average order total |
| Rate | Part divided by whole | Return rate |
| Distinct count | How many unique values | Active customers |

## 💻 Code Example

```python
from io import StringIO

import pandas as pd


ORDERS = """order_id,region,category,order_total,returned
O1001,North,Books,120.00,no
O1002,North,Books,35.50,yes
O1003,North,Games,89.99,no
O1004,South,Books,42.00,no
O1005,South,Games,64.25,yes
O1006,South,Games,58.00,no
"""


def load_orders(csv_text: str) -> pd.DataFrame:
    orders = pd.read_csv(StringIO(csv_text), dtype=str)
    orders["order_total"] = pd.to_numeric(orders["order_total"], errors="raise")
    orders["is_returned"] = orders["returned"].eq("yes")
    return orders


def category_metrics(orders: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        orders.groupby(["region", "category"], as_index=False)
        .agg(
            order_count=("order_id", "count"),
            revenue=("order_total", "sum"),
            average_order=("order_total", "mean"),
            returned_orders=("is_returned", "sum"),
        )
    )
    grouped["return_rate"] = grouped["returned_orders"] / grouped["order_count"]
    grouped["small_group_warning"] = grouped["order_count"] < 2
    return grouped.sort_values(["region", "category"]).reset_index(drop=True)


orders = load_orders(ORDERS)
print(category_metrics(orders))
```

The function names the grouped metrics clearly. `return_rate` is not magic: it is returned orders divided by total orders in that group.

## 📊 Metric Design Checklist

| Question | Why It Matters | Example |
|---|---|---|
| What is the group? | Prevents mixed meanings | Region and category |
| What is the numerator? | Makes rates explainable | Returned orders |
| What is the denominator? | Prevents false rates | Total orders |
| What is too small? | Avoids overclaiming | Fewer than 2 orders in the sample |
| What is private? | Protects people | Do not group by customer email publicly |

## ⚠️ Common Mistakes

- Grouping by raw customer names or emails in public reports.
- Reporting a rate without showing the count behind it.
- Averaging averages instead of aggregating from source rows.
- Forgetting `as_index=False` and making output harder for beginners to inspect.
- Treating small groups as meaningful trends.

## 💡 Reminder

Every business metric needs a plain-language definition before it needs code.

## 🧼 Clean-Code Lens

- Use named aggregations so output columns explain themselves.
- Calculate rates after counts and sums are available.
- Keep group definitions close to the report code.
- Add warning columns for small groups, missing categories, or unmatched joins.
- Separate private raw tables from public grouped summaries.

## 🧪 Practice Tasks

1. Add a `source_month` column and group by month and category.
2. Add `customer_id` and calculate unique customers per region.
3. Add a group with one order and explain its small-group warning.
4. Create a `high_value_order_count` metric for orders above 75.
5. Write a one-sentence definition for `return_rate`.

## ✅ Knowledge Check

1. What does split-apply-combine mean?
2. Why should a report show counts beside rates?
3. What does named aggregation improve?
4. Why is averaging pre-averaged groups risky?
5. Why might grouping by customer email violate privacy expectations?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: groupby source_month and category, sum, count
END

TASK 2
BEGIN
  CONSIDER: customer_id, nunique, public aggregate only
END

TASK 3
BEGIN
  CONSIDER: order_count threshold, warning column
END

TASK 4
BEGIN
  CONSIDER: boolean mask, sum of True values, named metric
END

TASK 5
BEGIN
  CONSIDER: returned_orders divided by order_count
END
```

## 🔗 Resources

- [Python 3.14 built-in types documentation](https://docs.python.org/3.14/library/stdtypes.html)
- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [pandas User Guide: Group by: split-apply-combine](https://pandas.pydata.org/pandas-docs/stable/user_guide/groupby.html)
- [pandas API reference: `DataFrame.groupby`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html)
- [pandas API reference: `DataFrame.agg`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.agg.html)

## 🧭 Takeaways

- Grouping turns rows into business metrics.
- Counts, sums, averages, and rates need clear definitions.
- Small groups and private identifiers need explicit caution.
- Named aggregations make reports easier to read, test, and maintain.
