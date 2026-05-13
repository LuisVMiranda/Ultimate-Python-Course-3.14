from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Kpi:
    name: str
    value: str
    status: str
    note: str


def build_support_kpis(tickets: pd.DataFrame) -> list[Kpi]:
    required = {"ticket_id", "team", "status", "reply_hours", "satisfaction"}
    missing = required.difference(tickets.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    clean = tickets.copy()
    clean["reply_hours"] = pd.to_numeric(clean["reply_hours"], errors="coerce")
    clean["satisfaction"] = pd.to_numeric(clean["satisfaction"], errors="coerce")

    if clean[["reply_hours", "satisfaction"]].isna().any().any():
        raise ValueError("Dashboard metrics need numeric reply_hours and satisfaction values.")

    open_share = clean["status"].eq("open").mean()
    average_reply = clean["reply_hours"].mean()
    average_satisfaction = clean["satisfaction"].mean()

    return [
        Kpi("Open ticket share", f"{open_share:.0%}", "watch" if open_share > 0.35 else "ok", "High share means queues may be building."),
        Kpi("Average reply hours", f"{average_reply:.1f}", "watch" if average_reply > 4 else "ok", "Slow replies affect customer trust."),
        Kpi("Average satisfaction", f"{average_satisfaction:.1f}/5", "watch" if average_satisfaction < 4 else "ok", "Low scores need qualitative review."),
    ]


sample = pd.DataFrame(
    [
        {"ticket_id": "T-1", "team": "Billing", "status": "closed", "reply_hours": "2.5", "satisfaction": "4.7"},
        {"ticket_id": "T-2", "team": "Support", "status": "open", "reply_hours": "5.0", "satisfaction": "3.8"},
        {"ticket_id": "T-3", "team": "Support", "status": "closed", "reply_hours": "3.0", "satisfaction": "4.3"},
    ]
)

for kpi in build_support_kpis(sample):
    print(f"{kpi.name}: {kpi.value} [{kpi.status}]")