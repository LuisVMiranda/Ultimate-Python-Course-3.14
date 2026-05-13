from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ORDERS = pd.DataFrame(
    [
        {"region": "North", "order_total": 120.00, "order_id": "O1001"},
        {"region": "North", "order_total": 89.99, "order_id": "O1002"},
        {"region": "West", "order_total": 64.25, "order_id": "O1003"},
        {"region": "South", "order_total": 75.00, "order_id": "O1004"},
        {"region": "South", "order_total": 140.00, "order_id": "O1005"},
        {"region": "East", "order_total": 38.00, "order_id": "O1006"},
    ]
)


def revenue_by_region(orders: pd.DataFrame, minimum_orders: int = 2) -> pd.DataFrame:
    required = {"region", "order_total", "order_id"}
    missing = required.difference(orders.columns)
    if missing:
        raise ValueError(f"Missing order columns: {sorted(missing)}")

    summary = (
        orders.groupby("region", as_index=False)
        .agg(order_count=("order_id", "count"), revenue=("order_total", "sum"))
        .sort_values("revenue", ascending=False)
    )
    safe_summary = summary.loc[summary["order_count"] >= minimum_orders].copy()
    return safe_summary


def save_region_revenue_chart(summary: pd.DataFrame, output_path: Path) -> None:
    if summary.empty:
        raise ValueError("No categories meet the minimum reporting threshold.")

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(summary["region"], summary["revenue"], color="#4C78A8")
    ax.set_title("Revenue by Region")
    ax.set_xlabel("Region")
    ax.set_ylabel("Revenue (USD)")
    ax.grid(axis="y", alpha=0.25)
    ax.text(
        0.01,
        -0.22,
        "Caveat: regions with fewer than 2 orders are suppressed.",
        transform=ax.transAxes,
        fontsize=9,
    )
    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=140)
    plt.close(fig)


chart_data = revenue_by_region(ORDERS)
save_region_revenue_chart(chart_data, Path("chart_output/region_revenue.png"))
print(chart_data.to_string(index=False))