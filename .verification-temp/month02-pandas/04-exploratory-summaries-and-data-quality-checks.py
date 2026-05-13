from io import StringIO

import pandas as pd


CSV_TEXT = """order_id,region,quantity,unit_price,returned
S001,North,2,120.50,false
S002,South,1,89.99,false
S003,,3,42.00,true
S004,North,1,0.00,false
"""


def explore_sales(csv_text: str) -> dict[str, object]:
    sales = pd.read_csv(StringIO(csv_text))
    prepared = sales.assign(
        quantity=pd.to_numeric(sales["quantity"], errors="coerce"),
        unit_price=pd.to_numeric(sales["unit_price"], errors="coerce"),
        revenue=lambda frame: frame["quantity"] * frame["unit_price"],
    )

    missing_counts = prepared.isna().sum().astype(int).to_dict()
    region_counts = prepared["region"].fillna("MISSING").value_counts().astype(int).to_dict()
    revenue_summary = prepared["revenue"].describe().round(2).to_dict()

    warnings: list[str] = []
    if missing_counts.get("region", 0):
        warnings.append("Some rows are missing region labels.")
    if (prepared["unit_price"] <= 0).any():
        warnings.append("Some rows have zero or negative unit prices and need review.")

    return {
        "row_count": int(len(prepared)),
        "missing_counts": missing_counts,
        "region_counts": region_counts,
        "revenue_summary": {key: float(value) for key, value in revenue_summary.items()},
        "warnings": warnings,
    }


print(explore_sales(CSV_TEXT))