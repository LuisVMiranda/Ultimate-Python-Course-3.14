from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


ALLOWED_TARGET_TYPES = {"local-function", "local-fixture", "training-app"}
ALLOWED_CATEGORIES = {"input-validation", "redaction", "access-control", "error-handling"}
BLOCKED_WORDS = {"production", "internet", "real-user", "credential-guessing", "denial-of-service"}


@dataclass(frozen=True)
class LabPlan:
    lab_id: str
    owner: str
    approver: str
    target_type: str
    categories: tuple[str, ...]
    notes: str


def load_lab_plan(path: Path) -> LabPlan:
    data = json.loads(path.read_text(encoding="utf-8"))
    return LabPlan(
        lab_id=str(data["lab_id"]),
        owner=str(data["owner"]),
        approver=str(data["approver"]),
        target_type=str(data["target_type"]),
        categories=tuple(str(item) for item in data["categories"]),
        notes=str(data.get("notes", "")),
    )


def validate_lab_plan(plan: LabPlan) -> list[str]:
    issues: list[str] = []
    if not plan.lab_id.startswith("LAB-"):
        issues.append("lab id must start with LAB-")
    if not plan.owner.strip():
        issues.append("owner is required")
    if not plan.approver.strip():
        issues.append("approver is required")
    if plan.target_type not in ALLOWED_TARGET_TYPES:
        issues.append("target type must be local or training-only")
    unknown_categories = sorted(set(plan.categories) - ALLOWED_CATEGORIES)
    if unknown_categories:
        issues.append(f"unknown categories: {', '.join(unknown_categories)}")
    combined_text = " ".join([plan.target_type, *plan.categories, plan.notes]).lower()
    if any(word in combined_text for word in BLOCKED_WORDS):
        issues.append("plan mentions blocked live-system or harmful activity")
    return issues


if __name__ == "__main__":
    example = LabPlan(
        lab_id="LAB-SEC-001",
        owner="appsec-trainee",
        approver="security-lead",
        target_type="local-fixture",
        categories=("input-validation", "redaction"),
        notes="Use fictional JSON fixtures only.",
    )
    print(validate_lab_plan(example))