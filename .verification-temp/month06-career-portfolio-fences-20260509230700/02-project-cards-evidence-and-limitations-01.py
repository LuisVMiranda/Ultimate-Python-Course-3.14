from dataclasses import dataclass


VALID_STATUSES = {"draft", "learning", "ready for feedback"}


@dataclass(frozen=True)
class ProjectCard:
    title: str
    problem: str
    evidence: tuple[str, ...]
    limitations: tuple[str, ...]
    status: str


def review_project_card(card: ProjectCard) -> list[str]:
    findings: list[str] = []
    if len(card.title.split()) < 2:
        findings.append("Project title should be descriptive.")
    if len(card.problem.split()) < 8:
        findings.append(f"{card.title}: problem statement is too vague.")
    if len(card.evidence) < 2:
        findings.append(f"{card.title}: include at least two proof points.")
    if not card.limitations:
        findings.append(f"{card.title}: include at least one honest limitation.")
    if card.status not in VALID_STATUSES:
        findings.append(f"{card.title}: use a realistic beginner status.")
    return findings


cards = (
    ProjectCard(
        title="Learning Log Validator",
        problem="Helps a learner check local study entries before saving a JSON report.",
        evidence=("README setup section", "unittest checks for empty topic and negative minutes"),
        limitations=("Local file output only; no account system.",),
        status="ready for feedback",
    ),
    ProjectCard(
        title="Dashboard",
        problem="Shows stuff.",
        evidence=("screenshot",),
        limitations=(),
        status="perfect",
    ),
)

for project in cards:
    print(project.title, review_project_card(project))