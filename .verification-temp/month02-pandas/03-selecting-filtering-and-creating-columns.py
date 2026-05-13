from io import StringIO

import pandas as pd


CSV_TEXT = """order_id,order_date,region,product,quantity,unit_price,customer_email
S001,2026-04-01,North,Notebook,2,120.50,a@example.com
S002,2026-04-02,South,Keyboard,1,89.99,b@example.com
S003,2026-04-03,North,Mouse,3,42.00,c@example.com
"""


def build_analysis_table(csv_text: str, region: str) -> pd.DataFrame:
    sales = pd.read_csv(StringIO(csv_text))
    prepared = sales.assign(
        order_date=pd.to_datetime(sales["order_date"], format="%Y-%m-%d"),
        revenue=pd.to_numeric(sales["quantity"]) * pd.to_numeric(sales["unit_price"]),
    )

    region_mask = prepared["region"].eq(region)
    public_columns = ["order_id", "order_date", "region", "product", "quantity", "revenue"]

    return prepared.loc[region_mask, public_columns].sort_values("order_date")


print(build_analysis_table(CSV_TEXT, "North").to_string(index=False))