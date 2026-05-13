from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


REQUIRED_COLUMNS = {"ticket_id", "team", "priority", "status", "hours_to_first_reply"}


@dataclass(frozen=True)
class SupportMetric:
    team: str
    ticket_count: int
    urgent_open_count: int
    average_first_reply_hours: float


def validate_columns(frame: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"Missing required column(s): {names}")


def summarize_support(frame: pd.DataFrame) -> list[SupportMetric]:
    validate_columns(frame)
    clean = frame.copy()
    clean["hours_to_first_reply"] = pd.to_numeric(
        clean["hours_to_first_reply"],
        errors="raise",
    )
    clean["is_urgent_open"] = (
        clean["priority"].eq("Urgent") & clean["status"].eq("open")
    )

    grouped = clean.groupby("team", sort=True).agg(
        ticket_count=("ticket_id", "count"),
        urgent_open_count=("is_urgent_open", "sum"),
        average_first_reply_hours=("hours_to_first_reply", "mean"),
    )

    return [
        SupportMetric(
            team=str(index),
            ticket_count=int(row.ticket_count),
            urgent_open_count=int(row.urgent_open_count),
            average_first_reply_hours=round(float(row.average_first_reply_hours), 2),
        )
        for index, row in grouped.iterrows()
    ]


def build_public_lines(metrics: list[SupportMetric]) -> list[str]:
    lines = ["# Support Summary", ""]
    for metric in metrics:
        lines.append(
            f"- {metric.team}: {metric.ticket_count} ticket(s), "
            f"{metric.urgent_open_count} urgent open ticket(s), "
            f"{metric.average_first_reply_hours:.2f} average reply hour(s)."
        )
    return lines
