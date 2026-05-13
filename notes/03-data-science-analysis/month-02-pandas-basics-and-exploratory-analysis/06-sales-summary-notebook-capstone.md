# Sales Summary Notebook Capstone

## ðŸŽ¯ Learning Outcomes

By the end of this lesson, you will be able to:

- Combine pandas loading, validation, preparation, exploration, and grouping.
- Build a notebook-style sales summary without depending on hidden notebook state.
- Keep raw private columns out of published outputs.
- Add lightweight tests for transformation and summary behavior.
- Write limitations that separate evidence from business interpretation.

## ðŸ§  Layman Explanation

A notebook-style report is a readable analysis path: load data, check it, prepare it, summarize it, and explain what the results do and do not mean. The notebook may be the presentation surface, but the important logic should still be organized as functions that can be tested.

> Key mental model: a professional notebook is a report with reusable code, not a scratchpad full of lucky cells.

This capstone uses a synthetic sales export so you can practice analysis without exposing real customers or private business records.

## ðŸŒ Why This Matters

Hiring managers and teammates do not only look at charts. They look for judgment: Did you validate inputs? Did you keep private data out of the report? Did you report limitations? Can someone rerun the work? Did your calculations have names and tests?

## ðŸ“š Capstone Design

| Component | Responsibility | Professional Signal |
|---|---|---|
| Loader | Read raw CSV text or file content | Clear input boundary |
| Validator | Check required columns and core value rules | Prevents quiet wrong reports |
| Preparation | Convert dates, numbers, booleans, and revenue | Makes metrics explainable |
| Exploration | Count rows, missing values, and warnings | Shows data-quality judgment |
| Summary | Group by region and calculate metrics | Answers the business question |
| Tests | Check behavior on small known data | Makes the notebook trustworthy |

## ðŸ’» Code Example

```python
from io import StringIO
from typing import Any

import pandas as pd


REQUIRED_COLUMNS = {
    "order_id",
    "order_date",
    "region",
    "product",
    "quantity",
    "unit_price",
    "returned",
}


def load_sales(csv_text: str) -> pd.DataFrame:
    sales = pd.read_csv(StringIO(csv_text))
    missing_columns = REQUIRED_COLUMNS.difference(sales.columns)

    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Sales export is missing required columns: {missing}")

    return sales


def prepare_sales(raw_sales: pd.DataFrame) -> pd.DataFrame:
    returned = raw_sales["returned"].map({"true": True, "false": False, True: True, False: False})
    if returned.isna().any():
        raise ValueError("Sales export contains unknown returned values")

    prepared = raw_sales.assign(
        order_date=pd.to_datetime(raw_sales["order_date"], format="%Y-%m-%d", errors="raise"),
        quantity=pd.to_numeric(raw_sales["quantity"], errors="raise"),
        unit_price=pd.to_numeric(raw_sales["unit_price"], errors="raise"),
        returned=returned,
    ).assign(revenue=lambda frame: frame["quantity"] * frame["unit_price"])

    if (prepared["quantity"] <= 0).any():
        raise ValueError("Quantity must be positive for every sale row")
    if (prepared["unit_price"] < 0).any():
        raise ValueError("Unit price cannot be negative")

    public_columns = ["order_id", "order_date", "region", "product", "quantity", "unit_price", "returned", "revenue"]
    return prepared.loc[:, public_columns]


def explore_sales(prepared: pd.DataFrame) -> dict[str, Any]:
    missing_counts = prepared.isna().sum().astype(int).to_dict()
    warnings: list[str] = []

    if missing_counts.get("region", 0):
        warnings.append("Some rows are missing region labels.")
    if prepared["order_id"].duplicated().any():
        warnings.append("Some order IDs appear more than once.")

    return {
        "row_count": int(len(prepared)),
        "date_min": str(prepared["order_date"].min().date()),
        "date_max": str(prepared["order_date"].max().date()),
        "missing_counts": missing_counts,
        "warnings": warnings,
        "limitations": [
            "This summary describes the provided export only.",
            "It does not prove why regions differ.",
            "Discounts, taxes, refunds, and fulfillment costs are not modeled.",
        ],
    }


def summarize_sales(prepared: pd.DataFrame) -> pd.DataFrame:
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

    summary = grouped.assign(
        average_order_value=grouped["total_revenue"] / grouped["order_count"],
        return_rate=grouped["returned_orders"] / grouped["order_count"],
    )

    return summary.sort_values("total_revenue", ascending=False).round(
        {"total_revenue": 2, "average_order_value": 2, "return_rate": 3}
    )


def build_sales_report(csv_text: str) -> tuple[dict[str, Any], pd.DataFrame]:
    raw_sales = load_sales(csv_text)
    prepared = prepare_sales(raw_sales)
    return explore_sales(prepared), summarize_sales(prepared)


SAMPLE_SALES = """order_id,order_date,region,product,quantity,unit_price,returned,customer_email
S001,2026-04-01,North,Notebook,2,120.50,false,a@example.com
S002,2026-04-02,South,Keyboard,1,89.99,false,b@example.com
S003,2026-04-03,North,Mouse,3,42.00,true,c@example.com
S004,2026-04-04,South,Notebook,1,120.50,false,d@example.com
"""


report, summary = build_sales_report(SAMPLE_SALES)
print(report)
print(summary.to_string(index=False))
```

The raw CSV includes `customer_email`, but the prepared and summarized outputs do not publish it. That is a deliberate least-data choice.

## ðŸ§ª Focused Test Example

```python
import unittest


class SalesReportTests(unittest.TestCase):
    def test_report_excludes_private_columns_and_summarizes_regions(self) -> None:
        report, summary = build_sales_report(SAMPLE_SALES)

        self.assertEqual(report["row_count"], 4)
        self.assertNotIn("customer_email", summary.columns)
        self.assertEqual(set(summary["region"]), {"North", "South"})
        self.assertAlmostEqual(float(summary.loc[summary["region"].eq("North"), "total_revenue"].iloc[0]), 367.0)

    def test_unknown_returned_value_fails_fast(self) -> None:
        bad_csv = SAMPLE_SALES.replace("false,a@example.com", "maybe,a@example.com")

        with self.assertRaises(ValueError):
            build_sales_report(bad_csv)


if __name__ == "__main__":
    unittest.main()
```

Tests do not make the analysis perfect, but they protect the calculation rules that the report depends on.

## ðŸ““ Notebook-Style Report Outline

| Notebook Section | Purpose | Evidence To Include |
|---|---|---|
| Question | State the business question | "How did sales differ by region in this export?" |
| Load and schema | Prove the file shape is usable | Required columns and row count |
| Preparation | Explain conversions and private-column removal | Revenue formula and public columns |
| Exploration | Show quality warnings | Missing counts, date range, duplicates |
| Summary | Present grouped metrics | Revenue, orders, AOV, return rate |
| Limitations | Prevent overclaiming | No causation, no costs, export-only scope |

## âš ï¸ Common Mistakes

- Letting notebook cell order hide required setup.
- Publishing raw rows with customer identifiers.
- Reporting only the highest revenue region without counts or return rates.
- Treating a synthetic capstone dataset as a real market conclusion.
- Forgetting to test transformations after changing metric definitions.

## ðŸ’¡ Reminder

The best beginner notebook is boring in the right places: clear load, clear checks, clear transformations, clear summaries, and clear limits.

## ðŸ§¼ Clean-Code Lens

- Move reusable notebook logic into functions.
- Keep raw, prepared, and summary tables separate.
- Publish aggregate tables instead of raw private rows.
- Add tests for validation failures and metric calculations.
- Write limitations as part of the report, not as an afterthought.

## ðŸ§ª Practice Tasks

1. Export `summary` to a CSV file named `sales-summary.csv`.
2. Add a grouped summary by `product`.
3. Add a warning when any region has fewer than two orders.
4. Add a test for a missing required column.
5. Write three notebook limitation bullets for a stakeholder audience.

## âœ… Knowledge Check

1. Why should notebook logic be organized into functions?
2. What private field appears in the raw sample but not the summary?
3. Which validation rule catches unknown `returned` values?
4. Why does the report include limitations?
5. What does the regional summary answer, and what does it not answer?

## ðŸ”‘ Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: summary.to_csv, index false, output path
END

TASK 2
BEGIN
  CONSIDER: groupby product, same metrics, product-level limits
END

TASK 3
BEGIN
  CONSIDER: order_count, threshold, warning list
END

TASK 4
BEGIN
  CONSIDER: remove column, load_sales, ValueError
END

TASK 5
BEGIN
  CONSIDER: export scope, no causation, costs and discounts excluded
END
```

## ðŸ”— Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `typing` documentation](https://docs.python.org/3.14/library/typing.html)
- [pandas User Guide](https://pandas.pydata.org/docs/user_guide/)
- [pandas User Guide: Group by split-apply-combine](https://pandas.pydata.org/docs/user_guide/groupby.html)
- [pandas User Guide: IO tools](https://pandas.pydata.org/docs/user_guide/io.html)

## ðŸ§­ Takeaways

- Notebook-style reports should still have testable, reusable code.
- Validation and preparation protect every later metric.
- Published summaries should use the least private data needed.
- A professional sales summary reports evidence, warnings, and limitations together.

