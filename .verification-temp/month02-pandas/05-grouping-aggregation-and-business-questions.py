from io import StringIO

import pandas as pd


CSV_TEXT = """order_id,region,product,quantity,unit_price,returned
S001,North,Notebook,2,120.50,false
S002,South,Keyboard,1,89.99,false
S003,North,Mouse,3,42.00,true
S004,South,Notebook,1,120.50,false
"""


def summarize_by_region(csv_text: str) -> pd.DataFrame:
    sales = pd.read_csv(StringIO(csv_text))
    prepared = sales.assign(
        quantity=pd.to_numeric(sales["quantity"], errors="raise"),
        unit_price=pd.to_numeric(sales["unit_price"], errors="raise"),
        returned=sales["returned"].map({"true": True, "false": False}),
        revenue=lambda frame: frame["quantity"] * frame["unit_price"],
    )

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

    return grouped.assign(
        average_order_value=grouped["total_revenue"] / grouped["order_count"],
        return_rate=grouped["returned_orders"] / grouped["order_count"],
    ).round({"total_revenue": 2, "average_order_value": 2, "return_rate": 3})


print(summarize_by_region(CSV_TEXT).to_string(index=False))