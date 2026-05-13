# Multi-Table Business Report Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine customer, product, order, and return tables into a report pipeline.
- Validate join cardinality before calculating metrics.
- Track unmatched rows and warnings in report output.
- Reshape monthly revenue into a leadership-friendly table.
- Test report behavior with `unittest`.

## 🧠 Layman Explanation

This capstone is the small version of a real analyst workflow. You receive several tables, prove how they connect, calculate business metrics, and publish only the safe summary.

The goal is not to make the biggest spreadsheet. The goal is to make a report that can be trusted.

> Key mental model: a professional report carries both numbers and evidence that the numbers were produced safely.

## 🌍 Why This Matters

Many entry-level data jobs involve multi-table reporting. You may need to combine orders, customers, product catalogs, returns, and monthly targets. A good analyst can explain the joins, defend the row counts, and show which rows were excluded or flagged.

This capstone uses synthetic data so learners can publish portfolio evidence without exposing customer names, emails, or real company data.

## 📚 Concept Walkthrough

| Step | Purpose | Quality Check |
|---|---|---|
| Load tables | Create controlled input frames | Required columns exist |
| Validate dimensions | Protect many-to-one joins | Keys are unique |
| Join facts to dimensions | Add region and category | `validate="many_to_one"` |
| Join returns | Mark returned orders | Missing return rows become `False` |
| Build metrics | Summarize revenue and returns | Counts and rates included |
| Build public output | Remove private columns | No names or emails exported |

## 💻 Code Example

```python
from io import StringIO
import unittest

import pandas as pd


CUSTOMERS = """customer_id,customer_name,email,region
C001,Ada Lovelace,ada@example.com,North
C002,Grace Hopper,grace@example.com,West
C003,Katherine Johnson,katherine@example.com,South
"""

PRODUCTS = """product_id,category,unit_cost
P01,Books,18.00
P02,Games,26.00
P03,Office,9.50
"""

ORDERS = """order_id,customer_id,product_id,order_month,quantity,order_total
O1001,C001,P01,2026-01,2,120.00
O1002,C001,P02,2026-01,1,89.99
O1003,C002,P02,2026-02,1,64.25
O1004,C003,P03,2026-02,5,75.00
O1005,C999,P01,2026-03,1,42.00
"""

RETURNS = """order_id,return_reason
O1003,damaged
O9999,unknown order
"""

REQUIRED_COLUMNS = {
    "customers": {"customer_id", "customer_name", "email", "region"},
    "products": {"product_id", "category", "unit_cost"},
    "orders": {"order_id", "customer_id", "product_id", "order_month", "quantity", "order_total"},
    "returns": {"order_id", "return_reason"},
}


def read_table(name: str, csv_text: str) -> pd.DataFrame:
    frame = pd.read_csv(StringIO(csv_text), dtype=str)
    missing = REQUIRED_COLUMNS[name].difference(frame.columns)
    if missing:
        raise ValueError(f"{name} missing columns: {sorted(missing)}")
    return frame


def require_unique(frame: pd.DataFrame, column: str, table_name: str) -> None:
    if not frame[column].is_unique:
        duplicates = frame.loc[frame[column].duplicated(), column].tolist()
        raise ValueError(f"{table_name}.{column} duplicates: {duplicates}")


def build_report(tables: dict[str, pd.DataFrame]) -> dict[str, object]:
    customers = tables["customers"]
    products = tables["products"]
    orders = tables["orders"].copy()
    returns = tables["returns"]

    require_unique(customers, "customer_id", "customers")
    require_unique(products, "product_id", "products")
    require_unique(returns, "order_id", "returns")

    orders["order_total"] = pd.to_numeric(orders["order_total"], errors="raise")
    orders["quantity"] = pd.to_numeric(orders["quantity"], errors="raise")

    enriched = orders.merge(
        customers[["customer_id", "region"]],
        how="left",
        on="customer_id",
        validate="many_to_one",
        indicator="customer_match",
    )
    unmatched_customers = int(enriched["customer_match"].eq("left_only").sum())
    enriched = enriched.drop(columns=["customer_match"])

    enriched = enriched.merge(
        products[["product_id", "category"]],
        how="left",
        on="product_id",
        validate="many_to_one",
        indicator="product_match",
    )
    unmatched_products = int(enriched["product_match"].eq("left_only").sum())
    enriched = enriched.drop(columns=["product_match"])

    enriched = enriched.merge(
        returns.assign(is_returned=True)[["order_id", "is_returned"]],
        how="left",
        on="order_id",
        validate="one_to_one",
    )
    enriched["is_returned"] = enriched["is_returned"].fillna(False).astype(bool)

    public_rows = enriched.dropna(subset=["region", "category"]).copy()
    metrics = (
        public_rows.groupby(["region", "category"], as_index=False)
        .agg(
            order_count=("order_id", "count"),
            units_sold=("quantity", "sum"),
            revenue=("order_total", "sum"),
            returned_orders=("is_returned", "sum"),
        )
    )
    metrics["return_rate"] = metrics["returned_orders"] / metrics["order_count"]

    monthly_revenue = public_rows.pivot_table(
        index="category",
        columns="order_month",
        values="order_total",
        aggfunc="sum",
        fill_value=0,
    )

    warnings = []
    if unmatched_customers:
        warnings.append(f"{unmatched_customers} order row(s) had unknown customers.")
    if unmatched_products:
        warnings.append(f"{unmatched_products} order row(s) had unknown products.")

    return {
        "row_counts": {
            "orders": int(len(orders)),
            "public_metric_orders": int(len(public_rows)),
            "unmatched_customers": unmatched_customers,
            "unmatched_products": unmatched_products,
        },
        "warnings": warnings,
        "metrics": metrics.to_dict(orient="records"),
        "monthly_revenue": monthly_revenue.reset_index().to_dict(orient="records"),
        "excluded_private_columns": ["customer_name", "email"],
    }


def load_capstone_tables() -> dict[str, pd.DataFrame]:
    return {
        "customers": read_table("customers", CUSTOMERS),
        "products": read_table("products", PRODUCTS),
        "orders": read_table("orders", ORDERS),
        "returns": read_table("returns", RETURNS),
    }


class ReportTests(unittest.TestCase):
    def test_report_tracks_unmatched_customer(self) -> None:
        report = build_report(load_capstone_tables())
        self.assertEqual(report["row_counts"]["unmatched_customers"], 1)
        self.assertTrue(report["warnings"])

    def test_public_report_excludes_private_columns(self) -> None:
        report = build_report(load_capstone_tables())
        text = str(report["metrics"]) + str(report["monthly_revenue"])
        self.assertNotIn("ada@example.com", text)
        self.assertIn("email", report["excluded_private_columns"])


if __name__ == "__main__":
    unittest.main()
```

This pipeline is small, but it models professional habits: validate dimensions, join with expected cardinality, preserve warnings, exclude private fields, and test report behavior.

## 🧾 Report Review Questions

| Review Question | Why It Matters |
|---|---|
| Were unmatched rows counted? | Prevents silent data loss |
| Were private fields excluded? | Protects customers and portfolio safety |
| Were joins validated? | Prevents accidental row multiplication |
| Were grouped metrics defined? | Makes business interpretation defensible |
| Were tests written? | Keeps the report stable during edits |

## ⚠️ Common Mistakes

- Joining customer names and emails into every public output table.
- Dropping unmatched orders without a warning.
- Calculating revenue before converting strings to numbers.
- Using many-to-many joins to hide duplicate dimension keys.
- Publishing totals without row counts or caveats.

## 💡 Reminder

Your report should say what it knows, what it excluded, and what needs review.

## 🧼 Clean-Code Lens

- Keep each pipeline step in a small function.
- Validate columns and unique keys before joining.
- Return dictionaries that can be serialized to JSON later.
- Test warnings and privacy boundaries, not only happy-path totals.
- Keep synthetic portfolio data separate from real workplace data.

## 🧪 Practice Tasks

1. Add a duplicate product ID and confirm the report raises a clear error.
2. Add an unmatched product ID in orders and create a warning for it.
3. Add `source_month` files from Lesson 03 and feed stacked orders into the capstone.
4. Add a metric for average order value by region and category.
5. Export the report dictionary to JSON after verifying no emails appear in it.

## ✅ Knowledge Check

1. Why does the capstone use `validate="many_to_one"` for customers and products?
2. Why are unmatched rows counted before interpretation?
3. What private columns are intentionally excluded from public output?
4. Why does the monthly revenue table use `pivot_table`?
5. What behavior do the `unittest` checks protect?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: duplicated product_id, require_unique, ValueError
END

TASK 2
BEGIN
  CONSIDER: product_match indicator, left_only count, warning text
END

TASK 3
BEGIN
  CONSIDER: stack_months, source_month, same required order columns
END

TASK 4
BEGIN
  CONSIDER: revenue divided by order_count, named metric
END

TASK 5
BEGIN
  CONSIDER: json.dumps, search for @, excluded_private_columns
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [pandas User Guide: Merge, join, concatenate and compare](https://pandas.pydata.org/pandas-docs/stable/user_guide/merging.html)
- [pandas User Guide: Reshaping and pivot tables](https://pandas.pydata.org/pandas-docs/stable/user_guide/reshaping.html)
- [pandas User Guide: Group by: split-apply-combine](https://pandas.pydata.org/pandas-docs/stable/user_guide/groupby.html)

## 🧭 Takeaways

- Multi-table reports need join evidence, not just final totals.
- Public outputs should exclude private customer fields by design.
- Pivot tables and grouped summaries answer different reporting questions.
- Tests protect report trust when input data or code changes.
