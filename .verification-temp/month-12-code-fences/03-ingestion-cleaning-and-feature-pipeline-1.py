from __future__ import annotations

import pandas as pd


REQUIRED_COLUMNS = {
    "account_id",
    "segment",
    "monthly_revenue",
    "support_tickets",
    "usage_score",
    "renewed",
}
PRIVATE_HINTS = ("name", "email", "phone", "address", "comment")


def private_columns(columns: list[str]) -> list[str]:
    return [
        column
        for column in columns
        if any(hint in column.lower() for hint in PRIVATE_HINTS)
    ]


def validate_contract(frame: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    private = private_columns(list(frame.columns))
    if private:
        raise ValueError(f"Private columns are not allowed: {private}")


def prepare_accounts(frame: pd.DataFrame) -> pd.DataFrame:
    validate_contract(frame)
    clean = frame.copy()

    clean["account_id"] = clean["account_id"].astype(str).str.strip()
    clean["segment"] = clean["segment"].astype(str).str.strip()
    clean["monthly_revenue"] = pd.to_numeric(clean["monthly_revenue"], errors="coerce")
    clean["support_tickets"] = pd.to_numeric(clean["support_tickets"], errors="coerce")
    clean["usage_score"] = pd.to_numeric(clean["usage_score"], errors="coerce")
    clean["renewed"] = clean["renewed"].astype(str).str.lower().map({"yes": True, "no": False})

    if clean[list(REQUIRED_COLUMNS)].isna().any().any():
        raise ValueError("Required columns contain missing or unparseable values.")
    if clean["account_id"].duplicated().any():
        raise ValueError("Account identifiers must be unique.")
    if (clean["monthly_revenue"] < 0).any() or (clean["support_tickets"] < 0).any():
        raise ValueError("Revenue and ticket counts cannot be negative.")
    if ((clean["usage_score"] < 0) | (clean["usage_score"] > 100)).any():
        raise ValueError("Usage score must be between 0 and 100.")

    clean["retention_risk_score"] = (
        (100 - clean["usage_score"]) * 0.5
        + clean["support_tickets"].clip(upper=10) * 3
        + (~clean["renewed"]).astype(int) * 20
    ).round(1)
    return clean


raw = pd.DataFrame(
    [
        {"account_id": "A-100", "segment": "Enterprise", "monthly_revenue": "1400", "support_tickets": "8", "usage_score": "62", "renewed": "yes"},
        {"account_id": "A-101", "segment": "Startup", "monthly_revenue": "300", "support_tickets": "2", "usage_score": "88", "renewed": "yes"},
        {"account_id": "A-102", "segment": "Enterprise", "monthly_revenue": "1800", "support_tickets": "11", "usage_score": "55", "renewed": "no"},
    ]
)

prepared = prepare_accounts(raw)
print(prepared[["account_id", "segment", "retention_risk_score"]])
