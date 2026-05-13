from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PortfolioPlan:
    learner_focus: str
    target_role_signal: str
    evidence_projects: tuple[str, ...]
    skill_gaps: tuple[str, ...]
    claim_boundary: str
    next_actions: tuple[str, ...]


def validate_plan(plan: PortfolioPlan) -> list[str]:
    issues: list[str] = []
    if len(plan.learner_focus.split()) < 4:
        issues.append("Describe the focus with more context.")
    if len(plan.evidence_projects) < 2:
        issues.append("List at least two evidence projects.")
    if len(plan.skill_gaps) < 2:
        issues.append("List at least two skill gaps.")
    if "not" not in plan.claim_boundary.lower() and "practice" not in plan.claim_boundary.lower():
        issues.append("Add a modest claim boundary.")
    if len(plan.next_actions) < 2:
        issues.append("List at least two next actions.")
    return issues


def render_plan(plan: PortfolioPlan) -> str:
    issues = validate_plan(plan)
    lines = [
        "# Realm-Focused Portfolio Plan",
        "",
        f"Focus: {plan.learner_focus}",
        f"Target role signal: {plan.target_role_signal}",
        f"Claim boundary: {plan.claim_boundary}",
        "",
        "## Evidence Projects",
        *[f"- {project}" for project in plan.evidence_projects],
        "",
        "## Skill Gaps",
        *[f"- {gap}" for gap in plan.skill_gaps],
        "",
        "## Next Actions",
        *[f"- {action}" for action in plan.next_actions],
        "",
        "## Review Issues",
    ]
    if issues:
        lines.extend(f"- {issue}" for issue in issues)
    else:
        lines.append("- No basic issues found; human review still required.")
    return "\n".join(lines)


def write_plan(plan: PortfolioPlan, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "portfolio-plan-draft.md"
    path.write_text(render_plan(plan), encoding="utf-8")
    return path


example_plan = PortfolioPlan(
    learner_focus="Python testing and quality for small command-line utilities.",
    target_role_signal="Junior Python developer interested in reliability and maintainable tools.",
    evidence_projects=(
        "Fictional invoice parser with regression tests.",
        "Local debugging practice set with clear failure notes.",
    ),
    skill_gaps=("More pytest fixture practice.", "More documentation for edge cases."),
    claim_boundary="This is practice evidence, not proof of job readiness or production approval.",
    next_actions=("Add one test-focused README section.", "Review profile wording for overclaims."),
)

print(write_plan(example_plan, Path("generated/month11-portfolio-plan-builder")))