from io import StringIO

import pandas as pd


JANUARY = """order_id,customer_id,order_total
O1001,C001,120.00
O1002,C002,89.99
"""

FEBRUARY = """order_id,customer_id,order_total
O2001,C001,35.50
O2002,C003,64.25
"""

REQUIRED_COLUMNS = ["order_id", "customer_id", "order_total"]


def read_month(csv_text: str, source_month: str) -> pd.DataFrame:
    frame = pd.read_csv(StringIO(csv_text), dtype=str)
    missing = set(REQUIRED_COLUMNS).difference(frame.columns)
    if missing:
        raise ValueError(f"{source_month} missing columns: {sorted(missing)}")
    output = frame.loc[:, REQUIRED_COLUMNS].copy()
    output["source_month"] = source_month
    return output


def stack_months(months: list[pd.DataFrame]) -> pd.DataFrame:
    stacked = pd.concat(months, ignore_index=True)
    stacked["order_total"] = pd.to_numeric(stacked["order_total"], errors="raise")
    return stacked


orders = stack_months([
    read_month(JANUARY, "2026-01"),
    read_month(FEBRUARY, "2026-02"),
])

print(orders)
print(orders.groupby("source_month", as_index=False)["order_total"].sum())