# Exploratory Summaries And Data Quality Checks

## ðŸŽ¯ Learning Outcomes

By the end of this lesson, you will be able to:

- Explain exploratory analysis in everyday language.
- Compute basic counts, missing-value checks, and numeric summaries with pandas.
- Separate data-quality warnings from business conclusions.
- Build a small summary report dictionary from a `DataFrame`.
- Identify why summary statistics can mislead when data quality is weak.

## ðŸ§  Layman Explanation

Exploratory analysis is a careful first look around the dataset. You are not proving a final answer yet. You are checking what is there, what is missing, what looks suspicious, and which questions the data may support.

> Key mental model: exploration is a flashlight, not a verdict.

pandas gives you fast summary tools such as `describe()`, `isna()`, `value_counts()`, and simple calculations. Your job is to use them with context.

## ðŸŒ Why This Matters

Business reports often fail because the analyst skipped exploration. A dashboard can show a revenue increase while half the rows are missing regions. A notebook can calculate an average order value while returns are mixed into sales. Exploratory checks reduce those risks before anyone acts on the report.

## ðŸ“š Concept Walkthrough

| Check | Plain Meaning | Risk It Catches |
|---|---|---|
| Row count | How many observations loaded | Incomplete exports |
| Missing counts | Blank or unavailable values by column | Broken joins, bad forms, optional fields |
| Numeric summary | Count, mean, min, max, quartiles | Outliers and impossible values |
| Category counts | Frequency of labels | Unexpected categories |
| Warning list | Human-readable concerns | Honest handoff to reviewers |

## ðŸ’» Code Example

```python
from io import StringIO

import pandas as pd


CSV_TEXT = """order_id,region,quantity,unit_price,returned
S001,North,2,120.50,false
S002,South,1,89.99,false
S003,,3,42.00,true
S004,North,1,0.00,false
"""


def explore_sales(csv_text: str) -> dict[str, object]:
    sales = pd.read_csv(StringIO(csv_text))
    prepared = sales.assign(
        quantity=pd.to_numeric(sales["quantity"], errors="coerce"),
        unit_price=pd.to_numeric(sales["unit_price"], errors="coerce"),
        revenue=lambda frame: frame["quantity"] * frame["unit_price"],
    )

    missing_counts = prepared.isna().sum().astype(int).to_dict()
    region_counts = prepared["region"].fillna("MISSING").value_counts().astype(int).to_dict()
    revenue_summary = prepared["revenue"].describe().round(2).to_dict()

    warnings: list[str] = []
    if missing_counts.get("region", 0):
        warnings.append("Some rows are missing region labels.")
    if (prepared["unit_price"] <= 0).any():
        warnings.append("Some rows have zero or negative unit prices and need review.")

    return {
        "row_count": int(len(prepared)),
        "missing_counts": missing_counts,
        "region_counts": region_counts,
        "revenue_summary": {key: float(value) for key, value in revenue_summary.items()},
        "warnings": warnings,
    }


print(explore_sales(CSV_TEXT))
```

The summary reports concerns separately from metrics. That keeps the reader from confusing "we calculated a number" with "the data is healthy."

## ðŸ“Š Summary Tool Table

| pandas Tool | Use | Review Habit |
|---|---|---|
| `isna().sum()` | Count missing values | Check before grouping |
| `value_counts()` | Count categories | Watch unexpected labels |
| `describe()` | Numeric distribution summary | Review min, max, and count |
| `round()` | Format for presentation | Do not round source data too early |
| `to_dict()` | Build reports | Convert for JSON-like output |

## âš ï¸ Common Mistakes

- Treating `describe()` as a complete analysis.
- Ignoring missing values because pandas still returns a number.
- Rounding too early and losing detail needed for review.
- Mixing warning text into chart labels instead of documenting it clearly.
- Publishing category counts that reveal sensitive groups in tiny samples.

## ðŸ’¡ Reminder

Exploratory summaries should answer two questions: what do we see, and what should we distrust or review?

## ðŸ§¼ Clean-Code Lens

- Keep warning rules near the summary code that creates the relevant metric.
- Convert pandas-specific scalar values before saving reports.
- Use named outputs such as `missing_counts` and `revenue_summary`.
- Avoid clever one-liners that hide quality checks.
- Separate data-quality statements from business recommendations.

## ðŸ§ª Practice Tasks

1. Add a warning when more than 25% of rows have missing regions.
2. Add a `returned` count to the report.
3. Add an impossible negative quantity and describe the warning you would expect.
4. Explain why `describe()` cannot prove that sales performance is good.
5. Add a note that tiny category counts may need privacy review.

## âœ… Knowledge Check

1. What is exploratory analysis?
2. Why should missing counts be checked before final summaries?
3. What can `describe()` show, and what can it not prove?
4. Why are warnings useful in a report dictionary?
5. Why can category counts still create privacy risk?

## ðŸ”‘ Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: missing region count, row count, percentage threshold
END

TASK 2
BEGIN
  CONSIDER: value_counts, returned column, boolean-like labels
END

TASK 3
BEGIN
  CONSIDER: quantity less than zero, impossible sale, review warning
END

TASK 4
BEGIN
  CONSIDER: summary only, context missing, causation not proven
END

TASK 5
BEGIN
  CONSIDER: small groups, re-identification, suppress or aggregate
END
```

## ðŸ”— Resources

- [Python 3.14 Floating-Point Arithmetic notes](https://docs.python.org/3.14/tutorial/floatingpoint.html)
- [pandas User Guide: Essential basic functionality](https://pandas.pydata.org/docs/user_guide/basics.html)
- [pandas `DataFrame.describe` API reference](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.describe.html)
- [pandas User Guide: Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)

## ðŸ§­ Takeaways

- Exploratory analysis finds evidence and risk before final claims.
- Missing values and suspicious values belong in the report.
- Summary statistics need interpretation and limitations.
- Warnings make analysis more trustworthy, not less professional.

