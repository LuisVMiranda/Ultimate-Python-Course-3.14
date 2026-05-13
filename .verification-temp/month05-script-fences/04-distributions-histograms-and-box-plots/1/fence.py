from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


TICKETS = pd.DataFrame(
    [
        {"plan": "Starter", "response_minutes": 12},
        {"plan": "Starter", "response_minutes": 18},
        {"plan": "Starter", "response_minutes": 44},
        {"plan": "Starter", "response_minutes": 95},
        {"plan": "Pro", "response_minutes": 8},
        {"plan": "Pro", "response_minutes": 10},
        {"plan": "Pro", "response_minutes": 11},
        {"plan": "Pro", "response_minutes": 28},
        {"plan": "Enterprise", "response_minutes": 6},
        {"plan": "Enterprise", "response_minutes": 7},
    ]
)


def clean_response_times(tickets: pd.DataFrame, minimum_group_size: int = 3) -> pd.DataFrame:
    required = {"plan", "response_minutes"}
    missing = required.difference(tickets.columns)
    if missing:
        raise ValueError(f"Missing ticket columns: {sorted(missing)}")

    data = tickets.copy()
    data["response_minutes"] = pd.to_numeric(data["response_minutes"], errors="raise")
    if (data["response_minutes"] < 0).any():
        raise ValueError("Response minutes cannot be negative.")

    counts = data["plan"].value_counts()
    safe_plans = counts.loc[counts >= minimum_group_size].index
    return data.loc[data["plan"].isin(safe_plans)].copy()


def save_response_distribution_charts(tickets: pd.DataFrame, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(tickets["response_minutes"], bins=5, color="#805AD5", edgecolor="white")
    ax.set_title("Support Response Time Distribution")
    ax.set_xlabel("Response minutes")
    ax.set_ylabel("Ticket count")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_dir / "response_histogram.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    tickets.boxplot(column="response_minutes", by="plan", ax=ax)
    ax.set_title("Response Time Spread by Plan")
    ax.set_xlabel("Plan")
    ax.set_ylabel("Response minutes")
    fig.suptitle("")
    fig.tight_layout()
    fig.savefig(output_dir / "response_boxplot.png", dpi=140)
    plt.close(fig)


safe_tickets = clean_response_times(TICKETS)
save_response_distribution_charts(safe_tickets, Path("chart_output"))
print(safe_tickets.groupby("plan")["response_minutes"].describe().to_string())