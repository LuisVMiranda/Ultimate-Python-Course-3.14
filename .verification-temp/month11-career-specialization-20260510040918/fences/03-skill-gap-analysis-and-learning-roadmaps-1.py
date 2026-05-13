from dataclasses import dataclass


@dataclass(frozen=True)
class SkillGap:
    skill: str
    importance: int
    confidence: int
    project_value: int
    next_task: str


def priority_score(gap: SkillGap) -> int:
    values = (gap.importance, gap.confidence, gap.project_value)
    if any(value < 1 or value > 5 for value in values):
        raise ValueError("Importance, confidence, and project value must be between 1 and 5.")
    return gap.importance + gap.project_value + (6 - gap.confidence)


def roadmap(gaps: list[SkillGap]) -> list[SkillGap]:
    return sorted(gaps, key=priority_score, reverse=True)


gaps = [
    SkillGap("Input validation", 5, 3, 5, "Add validation tests for three rejected examples."),
    SkillGap("Portfolio wording", 4, 2, 4, "Rewrite claims with evidence and limits."),
    SkillGap("Chart labeling", 3, 4, 3, "Add units and source notes to one chart."),
]

for gap in roadmap(gaps):
    print(f"{gap.skill}: priority {priority_score(gap)} -> {gap.next_task}")