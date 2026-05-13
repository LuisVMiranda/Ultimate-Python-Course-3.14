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