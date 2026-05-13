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