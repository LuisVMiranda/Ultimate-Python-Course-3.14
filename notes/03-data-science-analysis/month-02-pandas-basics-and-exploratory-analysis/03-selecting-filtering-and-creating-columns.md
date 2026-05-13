# Selecting, Filtering, And Creating Columns

## ðŸŽ¯ Learning Outcomes

By the end of this lesson, you will be able to:

- Select columns and rows with pandas in a readable way.
- Build boolean masks for business filters.
- Create derived columns without hiding calculation steps.
- Explain why accidental mutation can confuse analysis.
- Prepare a privacy-safe analysis table from raw sales data.

## ðŸ§  Layman Explanation

Selecting is choosing the columns or rows you need. Filtering is keeping rows that match a condition. Creating columns is adding useful calculated facts, such as revenue from `quantity * unit_price`.

> Key mental model: a good analysis table keeps only the evidence needed for the question and makes every new column explainable.

pandas can do these operations in one dense line. Professionals usually prefer a few clear steps that another analyst can review.

## ðŸŒ Why This Matters

Most analysis work is not the final chart. It is preparing the table that makes the final chart honest. If you filter out returns without saying so, include private columns in a shared export, or overwrite a column by accident, the report becomes hard to trust.

## ðŸ“š Concept Walkthrough

| Tool | Plain Meaning | Good Use |
|---|---|---|
| Column list | Keep selected fields | Publish only needed columns |
| `.loc` | Select by labels and conditions | Filter rows and choose columns clearly |
| Boolean mask | A True/False rule for each row | Keep one region or date range |
| `.assign()` | Create or replace columns by name | Add `revenue` without mutating raw input |
| Derived column | A calculated column | Revenue, month, return flag |

## ðŸ’» Code Example

```python
from io import StringIO

import pandas as pd


CSV_TEXT = """order_id,order_date,region,product,quantity,unit_price,customer_email
S001,2026-04-01,North,Notebook,2,120.50,a@example.com
S002,2026-04-02,South,Keyboard,1,89.99,b@example.com
S003,2026-04-03,North,Mouse,3,42.00,c@example.com
"""


def build_analysis_table(csv_text: str, region: str) -> pd.DataFrame:
    sales = pd.read_csv(StringIO(csv_text))
    prepared = sales.assign(
        order_date=pd.to_datetime(sales["order_date"], format="%Y-%m-%d"),
        revenue=pd.to_numeric(sales["quantity"]) * pd.to_numeric(sales["unit_price"]),
    )

    region_mask = prepared["region"].eq(region)
    public_columns = ["order_id", "order_date", "region", "product", "quantity", "revenue"]

    return prepared.loc[region_mask, public_columns].sort_values("order_date")


print(build_analysis_table(CSV_TEXT, "North").to_string(index=False))
```

The raw data includes `customer_email`, but the analysis table leaves it out because the sales summary does not need private contact data.

## ðŸ§­ Selection Patterns

| Need | Pattern | Why It Helps |
|---|---|---|
| Keep safe columns | `sales.loc[:, public_columns]` | Avoids accidental private exports |
| Keep matching rows | `sales.loc[mask, :]` | Makes the condition visible |
| Add a calculated value | `sales.assign(revenue=...)` | Shows where the column came from |
| Sort output | `.sort_values("order_date")` | Makes review easier |

## âš ï¸ Common Mistakes

- Keeping every raw column in a shared analysis file.
- Chaining many selections until the code is hard to debug.
- Creating a derived column without naming the business rule.
- Filtering out rows and forgetting to report how many were removed.
- Treating a filtered table as if it still represents the whole dataset.

## ðŸ’¡ Reminder

Every filtered table needs a sentence that says what was kept and what was excluded.

## ðŸ§¼ Clean-Code Lens

- Use named masks such as `region_mask` or `valid_amount_mask`.
- Keep public output columns in a named list.
- Use `.assign()` for readable derived columns.
- Avoid editing raw imported data in place when a prepared table is clearer.
- Count excluded rows when a filter changes the story.

## ðŸ§ª Practice Tasks

1. Add a `sales_channel` column and keep only `"Online"` rows.
2. Add a `month` column derived from `order_date`.
3. Add a helper that returns how many rows were excluded by a region filter.
4. Explain why `customer_email` is unnecessary for a revenue summary.
5. Sort the public table by `revenue` from highest to lowest.

## âœ… Knowledge Check

1. What is a boolean mask?
2. Why does the example use a `public_columns` list?
3. What does `.assign()` help communicate?
4. Why can filtering change the meaning of a summary?
5. Why should raw private columns be excluded early from shared tables?

## ðŸ”‘ Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: mask, sales_channel equality, loc
END

TASK 2
BEGIN
  CONSIDER: order_date dt accessor, month period or string label
END

TASK 3
BEGIN
  CONSIDER: total rows, kept rows, difference
END

TASK 4
BEGIN
  CONSIDER: aggregate revenue, privacy, least data needed
END

TASK 5
BEGIN
  CONSIDER: sort_values, ascending false, public table
END
```

## ðŸ”— Resources

- [Python 3.14 Data Structures tutorial](https://docs.python.org/3.14/tutorial/datastructures.html)
- [pandas User Guide: Indexing and selecting data](https://pandas.pydata.org/docs/user_guide/indexing.html)
- [pandas User Guide: Essential basic functionality](https://pandas.pydata.org/docs/user_guide/basics.html)
- [pandas User Guide: Copy-on-Write](https://pandas.pydata.org/docs/user_guide/copy_on_write.html)

## ðŸ§­ Takeaways

- Selection decides what evidence enters the analysis.
- Filters must be named and explainable.
- Derived columns should show their business rule.
- Privacy-safe output starts by keeping only necessary fields.

