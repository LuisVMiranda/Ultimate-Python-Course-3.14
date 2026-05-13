from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class DatasetRecord:
    dataset_name: str
    owner: str
    contains_financial_data: bool
    created_on: date
    retention_days: int
    legal_hold: bool


@dataclass(frozen=True)
class RetentionDecision:
    dataset_name: str
    action: str
    reason: str


def decide_retention(record: DatasetRecord, today: date) -> RetentionDecision:
    if record.retention_days < 1:
        raise ValueError("retention_days must be positive")
    if record.legal_hold:
        return RetentionDecision(record.dataset_name, "keep", "legal hold is active")

    cutoff = today - timedelta(days=record.retention_days)
    if record.created_on <= cutoff:
        return RetentionDecision(
            record.dataset_name,
            "would_delete",
            f"created on {record.created_on.isoformat()} is outside retention window",
        )

    return RetentionDecision(record.dataset_name, "keep", "inside retention window")


def build_retention_plan(records: list[DatasetRecord], today: date) -> list[RetentionDecision]:
    return [decide_retention(record, today) for record in records]


if __name__ == "__main__":
    records = [
        DatasetRecord("raw-import-april.csv", "finance", True, date(2026, 4, 1), 30, False),
        DatasetRecord("audit-evidence.json", "finance", True, date(2026, 1, 10), 365, False),
        DatasetRecord("dispute-case.csv", "support", True, date(2026, 1, 10), 30, True),
    ]
    for decision in build_retention_plan(records, today=date(2026, 5, 5)):
        print(decision)