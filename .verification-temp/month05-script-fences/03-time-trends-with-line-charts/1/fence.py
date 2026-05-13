from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ORDERS = pd.DataFrame(
    [
        {"order_month": "2026-01", "order_total": 120.00},
        {"order_month": "2026-01", "order_total": 89.99},
        {"order_month": "2026-02", "order_total": 64.25},
        {"order_month": "2026-04", "order_total": 75.00},
        {"order_month": "2026-04", "order_total": 140.00},
    ]
)


def monthly_revenue(orders: pd.DataFrame) -> pd.DataFrame:
    required = {"order_month", "order_total"}
    missing = required.difference(orders.columns)
    if missing:
        raise ValueError(f"Missing order columns: {sorted(missing)}")

    data = orders.copy()
    data["period"] = pd.to_datetime(data["order_month"], format="%Y-%m", errors="raise")
    data["order_total"] = pd.to_numeric(data["order_total"], errors="raise")

    grouped = (
        data.groupby("period", as_index=True)
        .agg(revenue=("order_total", "sum"))
        .sort_index()
    )

    full_index = pd.date_range(grouped.index.min(), grouped.index.max(), freq="MS")
    complete = grouped.reindex(full_index, fill_value=0)
    complete.index.name = "period"
    return complete.reset_index()


def save_monthly_revenue_chart(summary: pd.DataFrame, output_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(summary["period"], summary["revenue"], marker="o", color="#2F855A")
    ax.set_title("Monthly Revenue Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (USD)")
    ax.grid(alpha=0.25)
    ax.text(
        0.01,
        -0.24,
        "Caveat: missing months are filled with 0 to keep gaps visible.",
        transform=ax.transAxes,
        fontsize=9,
    )
    fig.autofmt_xdate()
    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=140)
    plt.close(fig)


trend = monthly_revenue(ORDERS)
save_monthly_revenue_chart(trend, Path("chart_output/monthly_revenue.png"))
print(trend.to_string(index=False))