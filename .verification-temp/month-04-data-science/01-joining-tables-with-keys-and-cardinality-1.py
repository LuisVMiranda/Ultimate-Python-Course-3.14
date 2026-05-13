from io import StringIO

import pandas as pd


CUSTOMERS = """customer_id,customer_name,email,region
C001,Ada Lovelace,ada@example.com,North
C002,Grace Hopper,grace@example.com,West
C003,Katherine Johnson,katherine@example.com,South
"""

ORDERS = """order_id,customer_id,order_total
O1001,C001,120.00
O1002,C001,35.50
O1003,C002,89.99
O1004,C999,42.00
"""


def load_table(csv_text: str) -> pd.DataFrame:
    return pd.read_csv(StringIO(csv_text), dtype=str)


def relationship_profile(customers: pd.DataFrame, orders: pd.DataFrame) -> dict[str, object]:
    customer_ids = set(customers["customer_id"])
    order_customer_ids = set(orders["customer_id"])
    return {
        "customer_rows": int(len(customers)),
        "order_rows": int(len(orders)),
        "customer_id_is_unique": bool(customers["customer_id"].is_unique),
        "orders_per_customer": orders["customer_id"].value_counts().to_dict(),
        "unmatched_order_customer_ids": sorted(order_customer_ids - customer_ids),
        "private_customer_columns": ["customer_name", "email"],
    }


customers = load_table(CUSTOMERS)
orders = load_table(ORDERS)
print(relationship_profile(customers, orders))