from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


FIELD_CLASSIFICATIONS = {
    "customer_name": "direct identifier",
    "customer_email": "direct identifier",
    "account_id": "financial identifier",
    "transaction_id": "operational identifier",
    "posted_date": "financial activity",
    "merchant": "financial activity",
    "amount": "financial value",
    "category": "derived business label",
    "review_reason": "derived signal",
}


@dataclass(frozen=True)
class FieldInventory:
    field_name: str
    classification: str
    purpose: str
    retention_days: int
    shared_with: str


def classify_field(field_name: str) -> str:
    normalized = field_name.strip().lower()
    return FIELD_CLASSIFICATIONS.get(normalized, "unknown - needs review")


def build_inventory(
    field_names: Iterable[str],
    purpose: str,
    retention_days: int,
    shared_with: str,
) -> list[FieldInventory]:
    if not purpose.strip():
        raise ValueError("purpose is required for a privacy inventory")
    if retention_days < 1:
        raise ValueError("retention_days must be positive")

    return [
        FieldInventory(
            field_name=name,
            classification=classify_field(name),
            purpose=purpose,
            retention_days=retention_days,
            shared_with=shared_with,
        )
        for name in field_names
    ]


def summarize_inventory(inventory: Iterable[FieldInventory]) -> dict[str, int]:
    summary: dict[str, int] = {}
    for item in inventory:
        summary[item.classification] = summary.get(item.classification, 0) + 1
    return summary


if __name__ == "__main__":
    fields = ["customer_name", "account_id", "amount", "category", "notes"]
    inventory = build_inventory(
        fields,
        purpose="monthly finance report for fictional local records",
        retention_days=90,
        shared_with="local analyst report only",
    )
    print(summarize_inventory(inventory))