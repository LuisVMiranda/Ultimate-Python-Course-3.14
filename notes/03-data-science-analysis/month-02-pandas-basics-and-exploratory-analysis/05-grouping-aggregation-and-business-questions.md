# Grouping, Aggregation, And Business Questions

## ðŸŽ¯ Learning Outcomes

By the end of this lesson, you will be able to:

- Explain grouping and aggregation in everyday language.
- Use pandas `groupby` to summarize sales by segment.
- Compute revenue, order count, average order value, and return rate.
- Connect grouped metrics to a specific business question.
- Document limitations when grouped results could be misleading.

## ðŸ§  Layman Explanation

Grouping means splitting a table into smaller piles that share a label. Aggregation means calculating one or more summary numbers for each pile. For example, "group sales by region, then calculate total revenue for each region."

> Key mental model: grouping turns many rows into one row per question segment.

The segment matters. Grouping by `region` answers a different question from grouping by `product` or `sales_channel`.

## ðŸŒ Why This Matters

Many analyst tasks are grouped summaries: revenue by region, tickets by priority, churn by plan, returns by product, or survey satisfaction by department. These summaries are useful only when the grouping column is reliable and the metric matches the question.

## ðŸ“š Concept Walkthrough

| Idea | Plain Meaning | Example |
|---|---|---|
| Grouping column | The label that creates piles | `region` |
| Aggregation | A calculation per pile | Sum revenue |
| Metric | A named measurement | Return rate |
| Segment | One group in the output | North, South, Online |
| Limitation | What the grouped table cannot prove | Why one region sold more |

## ðŸ’» Code Example

```python
from io import StringIO

import pandas as pd


CSV_TEXT = """order_id,region,product,quantity,unit_price,returned
S001,North,Notebook,2,120.50,false
S002,South,Keyboard,1,89.99,false
S003,North,Mouse,3,42.00,true
S004,South,Notebook,1,120.50,false
"""


def summarize_by_region(csv_text: str) -> pd.DataFrame:
    sales = pd.read_csv(StringIO(csv_text))
    prepared = sales.assign(
        quantity=pd.to_numeric(sales["quantity"], errors="raise"),
        unit_price=pd.to_numeric(sales["unit_price"], errors="raise"),
        returned=sales["returned"].map({"true": True, "false": False}),
        revenue=lambda frame: frame["quantity"] * frame["unit_price"],
    )

    grouped = (
        prepared.groupby("region", dropna=False)
        .agg(
            order_count=("order_id", "nunique"),
            total_units=("quantity", "sum"),
            total_revenue=("revenue", "sum"),
            returned_orders=("returned", "sum"),
        )
        .reset_index()
    )

    return grouped.assign(
        average_order_value=grouped["total_revenue"] / grouped["order_count"],
        return_rate=grouped["returned_orders"] / grouped["order_count"],
    ).round({"total_revenue": 2, "average_order_value": 2, "return_rate": 3})


print(summarize_by_region(CSV_TEXT).to_string(index=False))
```

The output answers a narrow question: what does this sample say about sales by region? It does not explain the cause of regional differences.

## ðŸ“ˆ Metric Design Table

| Metric | Formula | Review Question |
|---|---|---|
| Order count | Unique `order_id` count | Are duplicate rows possible? |
| Total units | Sum of `quantity` | Are returns mixed into quantity? |
| Total revenue | Sum of `quantity * unit_price` | Are discounts, tax, and refunds excluded? |
| Average order value | Revenue divided by orders | Are tiny order counts distorting the average? |
| Return rate | Returned orders divided by orders | Is the `returned` field complete and reliable? |

## âš ï¸ Common Mistakes

- Grouping by a column with missing or inconsistent labels.
- Reporting averages without counts.
- Comparing groups with very different sample sizes as if they are equally reliable.
- Forgetting that grouped summaries do not prove causation.
- Using raw customer identifiers as grouping labels in shared output.

## ðŸ’¡ Reminder

Every grouped table should name the grouping column, the metric formulas, and at least one limitation.

## ðŸ§¼ Clean-Code Lens

- Prepare derived columns before grouping.
- Use named aggregations so output columns are readable.
- Include counts beside rates and averages.
- Keep grouping functions small and reusable.
- Round presentation output, not source calculations.

## ðŸ§ª Practice Tasks

1. Change the grouping from `region` to `product`.
2. Add a `sales_channel` column and summarize by channel.
3. Add a limitation note for groups with fewer than three orders.
4. Explain why average order value needs `order_count` beside it.
5. Add a check for unmapped `returned` values.

## âœ… Knowledge Check

1. What is grouping?
2. What is aggregation?
3. Why should rates and averages be reported with counts?
4. What does `dropna=False` protect against in grouped output?
5. Why can a grouped table show difference without proving cause?

## ðŸ”‘ Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: groupby product, same named aggregations
END

TASK 2
BEGIN
  CONSIDER: sales_channel column, segment comparison, counts
END

TASK 3
BEGIN
  CONSIDER: order_count threshold, reliability warning
END

TASK 4
BEGIN
  CONSIDER: denominator, small sample, interpretation risk
END

TASK 5
BEGIN
  CONSIDER: map result, missing booleans, ValueError
END
```

## ðŸ”— Resources

- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [pandas User Guide: Group by split-apply-combine](https://pandas.pydata.org/docs/user_guide/groupby.html)
- [pandas User Guide: Essential basic functionality](https://pandas.pydata.org/docs/user_guide/basics.html)
- [pandas User Guide: Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)

## ðŸ§­ Takeaways

- Grouping summarizes rows by a chosen segment.
- Aggregations must match the business question.
- Counts protect rates and averages from misleading interpretation.
- Grouped summaries need limitations, especially with small or messy groups.

