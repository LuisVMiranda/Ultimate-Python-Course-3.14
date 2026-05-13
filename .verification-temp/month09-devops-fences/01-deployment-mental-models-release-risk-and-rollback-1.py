from dataclasses import dataclass


@dataclass(frozen=True)
class ReleaseChange:
    service: str
    version: str
    environment: str
    changes_database: bool = False
    changes_secrets: bool = False
    customer_facing: bool = True


def classify_release(change: ReleaseChange) -> str:
    score = 0
    if change.environment == "production":
        score += 2
    if change.customer_facing:
        score += 1
    if change.changes_database:
        score += 3
    if change.changes_secrets:
        score += 3

    if score >= 5:
        return "high"
    if score >= 2:
        return "medium"
    return "low"


example = ReleaseChange(
    service="billing-api",
    version="2026.05.04",
    environment="production",
    changes_database=True,
)

print(classify_release(example))