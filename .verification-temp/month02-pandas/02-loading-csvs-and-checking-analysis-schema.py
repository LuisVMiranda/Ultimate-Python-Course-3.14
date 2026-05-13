from io import StringIO

import pandas as pd


REQUIRED_COLUMNS = {"order_id", "order_date", "region", "product", "quantity", "unit_price"}


def load_sales(csv_text: str) -> pd.DataFrame:
    sales = pd.read_csv(StringIO(csv_text), dtype={"order_id": "string", "region": "string", "product": "string"})
    missing_columns = REQUIRED_COLUMNS.difference(sales.columns)

    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Sales file is missing required columns: {missing}")

    prepared = sales.assign(
        order_date=pd.to_datetime(sales["order_date"], format="%Y-%m-%d", errors="raise"),
        quantity=pd.to_numeric(sales["quantity"], errors="raise"),
        unit_price=pd.to_numeric(sales["unit_price"], errors="raise"),
    )

    if (prepared["quantity"] <= 0).any():
        raise ValueError("Sales file contains non-positive quantities")
    if (prepared["unit_price"] < 0).any():
        raise ValueError("Sales file contains negative unit prices")

    return prepared


CSV_TEXT = """order_id,order_date,region,product,quantity,unit_price
S001,2026-04-01,North,Notebook,2,120.50
S002,2026-04-02,South,Keyboard,1,89.99
"""

print(load_sales(CSV_TEXT).dtypes.astype(str).to_dict())