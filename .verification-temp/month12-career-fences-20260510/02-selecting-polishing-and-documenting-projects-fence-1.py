from dataclasses import dataclass


@dataclass(frozen=True)
class ProjectReadiness:
    name: str
    has_readme: bool
    has_usage_example: bool
    has_tests_or_checks: bool
    has_limitations: bool
    uses_sanitized_data: bool


def readiness_score(project: ProjectReadiness) -> int:
    checks = (
        project.has_readme,
        project.has_usage_example,
        project.has_tests_or_checks,
        project.has_limitations,
        project.uses_sanitized_data,
    )
    return sum(1 for check in checks if check)


def review_label(project: ProjectReadiness) -> str:
    score = readiness_score(project)
    if score == 5:
        return "strong_candidate"
    if score >= 3:
        return "needs_polish"
    return "not_ready"


projects = [
    ProjectReadiness("Fictional Task Auditor", True, True, True, True, True),
    ProjectReadiness("Old Practice Script", False, False, False, False, True),
]

for project in projects:
    print(project.name, readiness_score(project), review_label(project))