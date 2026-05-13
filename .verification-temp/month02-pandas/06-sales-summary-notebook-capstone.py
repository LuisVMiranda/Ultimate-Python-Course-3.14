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