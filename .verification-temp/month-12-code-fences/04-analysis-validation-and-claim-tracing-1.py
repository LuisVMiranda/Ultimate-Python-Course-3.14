from __future__ import annotations

from dataclasses import asdict, dataclass

import pandas as pd


MIN_ACCOUNTS_PER_SEGMENT = 2


@dataclass(frozen=True)
class Claim:
    claim_id: str
    statement: str
    evidence_metric: str
    evidence_value: float
    limitation: str
    next_action: str


def segment_metrics(prepared: pd.DataFrame) -> pd.DataFrame:
    summary = (
        prepared.groupby("segment", as_index=False)
        .agg(
            accounts=("account_id", "nunique"),
            average_risk=("retention_risk_score", "mean"),
            renewal_rate=("renewed", "mean"),
            monthly_revenue=("monthly_revenue", "sum"),
        )
        .sort_values(["average_risk", "monthly_revenue"], ascending=False)
    )
    return summary.loc[summary["accounts"] >= MIN_ACCOUNTS_PER_SEGMENT].copy()


def build_priority_claim(summary: pd.DataFrame) -> Claim:
    if summary.empty:
        raise ValueError("No segment has enough records for a publishable claim.")

    top = summary.iloc[0]
    segment = str(top["segment"])
    average_risk = float(top["average_risk"])
    renewal_rate = float(top["renewal_rate"])

    return Claim(
        claim_id="retention-priority-segment",
        statement=f"{segment} should be reviewed first for retention outreach.",
        evidence_metric="average_risk",
        evidence_value=round(average_risk, 2),
        limitation="This ranking uses synthetic observational data and does not prove what caused the risk.",
        next_action=f"Review {segment} onboarding and support history before changing outreach policy.",
    )


prepared = pd.DataFrame(
    [
        {"account_id": "A-100", "segment": "Enterprise", "monthly_revenue": 1400, "renewed": True, "retention_risk_score": 43.0},
        {"account_id": "A-101", "segment": "Enterprise", "monthly_revenue": 1800, "renewed": False, "retention_risk_score": 72.5},
        {"account_id": "A-102", "segment": "Startup", "monthly_revenue": 300, "renewed": True, "retention_risk_score": 12.0},
        {"account_id": "A-103", "segment": "Startup", "monthly_revenue": 500, "renewed": True, "retention_risk_score": 18.0},
    ]
)

summary = segment_metrics(prepared)
claim = build_priority_claim(summary)
print(summary)
print(asdict(claim))
