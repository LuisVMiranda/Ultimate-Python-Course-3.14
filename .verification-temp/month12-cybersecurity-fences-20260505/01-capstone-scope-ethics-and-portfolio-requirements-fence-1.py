from __future__ import annotations

from dataclasses import dataclass


ALLOWED_PROJECT_TYPES = {"local-evidence-review", "secure-config-review", "training-log-review"}
BLOCKED_WORDS = {"production", "internet", "credential-guessing", "exploit", "denial-of-service"}


@dataclass(frozen=True)
class CapstonePlan:
    project_id: str
    project_type: str
    owner: str
    approver: str
    objective: str
    data_source: str
    refusal_notes: str


def validate_capstone_plan(plan: CapstonePlan) -> list[str]:
    issues: list[str] = []
    if not plan.project_id.startswith("CAP-"):
        issues.append("project id must start with CAP-")
    if plan.project_type not in ALLOWED_PROJECT_TYPES:
        issues.append("project type must be defensive and local")
    if not plan.owner.strip():
        issues.append("owner is required")
    if not plan.approver.strip():
        issues.append("approver is required")
    combined_scope = " ".join([plan.objective, plan.data_source, plan.refusal_notes]).lower()
    if any(word in combined_scope for word in BLOCKED_WORDS):
        issues.append("scope mentions blocked activity")
    if "fictional" not in combined_scope and "local" not in combined_scope:
        issues.append("scope must identify local or fictional data")
    return issues


def portfolio_summary(plan: CapstonePlan) -> str:
    issues = validate_capstone_plan(plan)
    status = "READY" if not issues else "REVISE"
    return f"{plan.project_id}: {status} - {plan.project_type}"


if __name__ == "__main__":
    plan = CapstonePlan(
        project_id="CAP-SEC-1201",
        project_type="local-evidence-review",
        owner="learner",
        approver="course-mentor",
        objective="Review fictional local evidence files and produce redacted findings.",
        data_source="Local training fixture only.",
        refusal_notes="Refuses network activity, password attempts, and real user data.",
    )
    print(portfolio_summary(plan))
    print(validate_capstone_plan(plan))