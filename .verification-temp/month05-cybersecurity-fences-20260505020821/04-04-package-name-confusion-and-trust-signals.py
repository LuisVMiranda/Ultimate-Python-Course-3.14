from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher


APPROVED_NAMES = {"requests", "httpx", "fastapi", "company-data-client"}


@dataclass(frozen=True)
class NameReview:
    package: str
    normalized: str
    label: str
    evidence: str
    next_step: str


def normalize_package_name(name: str) -> str:
    normalized = name.strip().lower().replace("_", "-").replace(".", "-")
    while "--" in normalized:
        normalized = normalized.replace("--", "-")
    return normalized


def closest_approved_name(name: str, approved: set[str]) -> tuple[str, float]:
    normalized = normalize_package_name(name)
    best_name = ""
    best_score = 0.0
    for candidate in approved:
        score = SequenceMatcher(None, normalized, normalize_package_name(candidate)).ratio()
        if score > best_score:
            best_name = candidate
            best_score = score
    return best_name, best_score


def review_package_name(name: str, approved: set[str] = APPROVED_NAMES) -> NameReview:
    normalized = normalize_package_name(name)
    normalized_approved = {normalize_package_name(item) for item in approved}
    closest, score = closest_approved_name(name, approved)

    if normalized in normalized_approved:
        return NameReview(name, normalized, "approved_name_match", "name matches approved list", "Confirm version and source policy.")

    if score >= 0.82:
        return NameReview(
            name,
            normalized,
            "similar_name_review",
            f"name is {score:.0%} similar to approved name '{closest}'",
            "Confirm this is not a typo or namespace confusion.",
        )

    if normalized.startswith("company-"):
        return NameReview(
            name,
            normalized,
            "internal_namespace_review",
            "name appears to use an internal-style prefix",
            "Confirm index routing and avoid exposing private package names.",
        )

    return NameReview(name, normalized, "new_name_review", "name is not in approved fixture list", "Review source, owner, purpose, and version policy.")


for package in ["requests", "request", "company_data_client", "company-payroll-client", "yaml"]:
    print(review_package_name(package))