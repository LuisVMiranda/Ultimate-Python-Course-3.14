from io import StringIO

import pandas as pd


CUSTOMERS = """customer_id,region
C001,North
C002,West
C003,South
"""

ORDERS = """order_id,customer_id,order_total
O1001,C001,120.00
O1002,C001,35.50
O1003,C002,89.99
O1004,C999,42.00
"""


def read_csv_text(csv_text: str) -> pd.DataFrame:
    return pd.read_csv(StringIO(csv_text), dtype=str)


def merge_orders_to_customers(orders: pd.DataFrame, customers: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    merged = orders.merge(
        customers,
        how="left",
        on="customer_id",
        validate="many_to_one",
        indicator=True,
    )
    audit = merged["_merge"].value_counts().reindex(["both", "left_only", "right_only"], fill_value=0)
    clean = merged.drop(columns=["_merge"]).copy()
    clean["order_total"] = pd.to_numeric(clean["order_total"], errors="raise")
    return clean, audit.astype(int).to_dict()


orders = read_csv_text(ORDERS)
customers = read_csv_text(CUSTOMERS)
merged_orders, merge_audit = merge_orders_to_customers(orders, customers)

print(merged_orders)
print(merge_audit)