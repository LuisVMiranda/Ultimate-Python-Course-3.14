from __future__ import annotations

import pandas as pd


REQUIRED_COLUMNS = {"month", "team", "tickets", "resolved"}


def prepare_monthly_support(frame: pd.DataFrame) -> pd.DataFrame:
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(sorted(missing))}")

    clean = frame.copy()
    clean["tickets"] = pd.to_numeric(clean["tickets"], errors="raise")
    clean["resolved"] = pd.to_numeric(clean["resolved"], errors="raise")
    if (clean[["tickets", "resolved"]] < 0).any().any():
        raise ValueError("Ticket counts cannot be negative.")
    if (clean["resolved"] > clean["tickets"]).any():
        raise ValueError("Resolved count cannot exceed ticket count.")

    clean["resolution_rate"] = clean["resolved"] / clean["tickets"]
    return clean.sort_values(["month", "team"]).reset_index(drop=True)


def summarize_for_notebook(frame: pd.DataFrame) -> pd.DataFrame:
    prepared = prepare_monthly_support(frame)
    return prepared.groupby("team", as_index=False).agg(
        tickets=("tickets", "sum"),
        resolved=("resolved", "sum"),
        average_resolution_rate=("resolution_rate", "mean"),
    )


if __name__ == "__main__":
    sample = pd.DataFrame(
        [
            {"month": "2026-04", "team": "Billing", "tickets": 40, "resolved": 34},
            {"month": "2026-04", "team": "Product", "tickets": 30, "resolved": 21},
            {"month": "2026-05", "team": "Billing", "tickets": 35, "resolved": 32},
        ]
    )
    print(summarize_for_notebook(sample).to_string(index=False))
