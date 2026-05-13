from io import StringIO

import pandas as pd


SALES_CSV = """order_id,region,product,amount
S001,North,Notebook,120.50
S002,South,Keyboard,89.99
S003,North,Mouse,42.00
"""


def first_inspection(csv_text: str) -> dict[str, object]:
    sales = pd.read_csv(StringIO(csv_text))

    return {
        "rows": int(sales.shape[0]),
        "columns": list(sales.columns),
        "dtypes": {column: str(dtype) for column, dtype in sales.dtypes.items()},
        "sample_regions": sorted(sales["region"].dropna().unique().tolist()),
    }


print(first_inspection(SALES_CSV))