from dataclasses import dataclass


@dataclass(frozen=True)
class Milestone:
    title: str
    acceptance_checks: tuple[str, ...]
    risks: tuple[str, ...]
    evidence: tuple[str, ...]


def review_milestones(milestones: tuple[Milestone, ...]) -> list[str]:
    issues: list[str] = []
    if not milestones:
        return ["At least one milestone is required."]
    if len(milestones) > 5:
        issues.append("Too many milestones for a first version.")
    for milestone in milestones:
        if not milestone.acceptance_checks:
            issues.append(f"{milestone.title}: missing acceptance checks.")
        if not milestone.evidence:
            issues.append(f"{milestone.title}: missing evidence.")
        if not milestone.risks:
            issues.append(f"{milestone.title}: missing risk note.")
    return issues


plan = (
    Milestone(
        title="Validate entries",
        acceptance_checks=("Reject entries without date", "Reject negative minutes"),
        risks=("Input format may grow too soon",),
        evidence=("Unit test for invalid entry",),
    ),
    Milestone(
        title="Write Markdown summary",
        acceptance_checks=("Include title, totals, and next action"),
        risks=("Report may become too decorative",),
        evidence=("Generated sample summary file",),
    ),
)

print(review_milestones(plan))