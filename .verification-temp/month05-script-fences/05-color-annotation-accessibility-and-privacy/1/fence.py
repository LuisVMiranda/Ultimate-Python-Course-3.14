from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


CHANNELS = pd.DataFrame(
    [
        {"channel": "Search", "orders": 120, "refund_rate": 0.04},
        {"channel": "Email", "orders": 88, "refund_rate": 0.08},
        {"channel": "Partner", "orders": 34, "refund_rate": 0.12},
        {"channel": "VIP Referral", "orders": 4, "refund_rate": 0.25},
    ]
)


def public_refund_summary(channels: pd.DataFrame, minimum_orders: int = 10) -> pd.DataFrame:
    required = {"channel", "orders", "refund_rate"}
    missing = required.difference(channels.columns)
    if missing:
        raise ValueError(f"Missing channel columns: {sorted(missing)}")

    data = channels.copy()
    data["orders"] = pd.to_numeric(data["orders"], errors="raise")
    data["refund_rate"] = pd.to_numeric(data["refund_rate"], errors="raise")
    if ((data["refund_rate"] < 0) | (data["refund_rate"] > 1)).any():
        raise ValueError("Refund rates must be between 0 and 1.")

    return data.loc[data["orders"] >= minimum_orders].sort_values("refund_rate", ascending=False)


def save_refund_chart(summary: pd.DataFrame, output_path: Path) -> dict[str, object]:
    colors = ["#D95F02" if rate >= 0.10 else "#4C78A8" for rate in summary["refund_rate"]]

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(summary["channel"], summary["refund_rate"] * 100, color=colors)
    ax.set_title("Partner channel has the highest reviewed refund rate")
    ax.set_xlabel("Acquisition channel")
    ax.set_ylabel("Refund rate (%)")
    ax.set_ylim(0, max(15, float(summary["refund_rate"].max() * 120)))
    ax.grid(axis="y", alpha=0.25)

    highest = summary.iloc[0]
    ax.annotate(
        f"{highest['refund_rate']:.0%} refund rate",
        xy=(0, highest["refund_rate"] * 100),
        xytext=(0.4, highest["refund_rate"] * 100 + 2),
        arrowprops={"arrowstyle": "->", "color": "#333333"},
    )
    ax.text(
        0.01,
        -0.24,
        "Caveat: channels with fewer than 10 orders are suppressed.",
        transform=ax.transAxes,
        fontsize=9,
    )
    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=140)
    plt.close(fig)

    return {
        "file": str(output_path),
        "metric": "refund_rate = refunded orders / total orders",
        "suppression_rule": "Hide channels with fewer than 10 orders.",
        "caveat": "High refund rate may reflect product mix, sample size, or channel quality.",
    }


safe_summary = public_refund_summary(CHANNELS)
metadata = save_refund_chart(safe_summary, Path("chart_output/refund_rate_by_channel.png"))
print(metadata)