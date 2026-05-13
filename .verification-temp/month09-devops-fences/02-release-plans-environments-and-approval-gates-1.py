from dataclasses import dataclass


ALLOWED_ENVIRONMENTS = {"dev", "staging", "production"}


@dataclass(frozen=True)
class ReleasePlan:
    service: str
    version: str
    environment: str
    mode: str = "plan"
    approval: str = ""
    rollback_version: str = ""


def validate_plan(plan: ReleasePlan) -> list[str]:
    errors: list[str] = []
    if not plan.service.replace("-", "").isalnum():
        errors.append("service must use letters, numbers, and hyphens")
    if plan.environment not in ALLOWED_ENVIRONMENTS:
        errors.append("environment must be dev, staging, or production")
    if plan.mode not in {"plan", "apply"}:
        errors.append("mode must be plan or apply")
    if plan.environment == "production" and plan.version == "latest":
        errors.append("production releases must use a pinned version")
    if plan.environment == "production" and not plan.rollback_version:
        errors.append("production releases need a rollback version")
    if plan.environment == "production" and plan.mode == "apply":
        expected = f"APPROVE-{plan.service}-{plan.version}"
        if plan.approval != expected:
            errors.append("production apply requires an exact approval token")
    return errors


candidate = ReleasePlan(
    service="orders-api",
    version="2026.05.04",
    environment="production",
    mode="plan",
    rollback_version="2026.04.28",
)

print(validate_plan(candidate))