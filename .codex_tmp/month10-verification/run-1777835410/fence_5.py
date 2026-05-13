from __future__ import annotations

from html import escape

import pandas as pd


PRIVATE_COLUMN_HINTS = ("name", "email", "phone", "comment")
MIN_PUBLIC_GROUP_SIZE = 3


def detect_private_columns(columns: list[str]) -> list[str]:
    return [
        column
        for column in columns
        if any(hint in column.lower() for hint in PRIVATE_COLUMN_HINTS)
    ]


def build_public_team_summary(tickets: pd.DataFrame) -> pd.DataFrame:
    private_columns = detect_private_columns(list(tickets.columns))
    if private_columns:
        raise ValueError(f"Private columns are not allowed in public dashboard output: {private_columns}")

    summary = (
        tickets.groupby("team", as_index=False)
        .agg(ticket_count=("ticket_id", "count"), average_reply_hours=("reply_hours", "mean"))
        .sort_values("ticket_count", ascending=False)
    )
    public = summary.loc[summary["ticket_count"] >= MIN_PUBLIC_GROUP_SIZE].copy()
    public["average_reply_hours"] = public["average_reply_hours"].round(1)
    return public


def render_accessible_table(summary: pd.DataFrame) -> str:
    caption = "Team-level support summary. Small teams are suppressed for privacy."
    table = summary.to_html(index=False, escape=True, classes="summary-table")
    return f"<p>{escape(caption)}</p>\n{table}"


sample = pd.DataFrame(
    [
        {"ticket_id": "T-1", "team": "Billing", "reply_hours": 2.0},
        {"ticket_id": "T-2", "team": "Billing", "reply_hours": 3.0},
        {"ticket_id": "T-3", "team": "Billing", "reply_hours": 4.0},
        {"ticket_id": "T-4", "team": "VIP", "reply_hours": 1.0},
    ]
)

print(render_accessible_table(build_public_team_summary(sample)))