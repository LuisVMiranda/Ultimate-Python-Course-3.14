from dataclasses import dataclass


@dataclass(frozen=True)
class ProblemCard:
    project: str
    problem: str
    context: str
    impact: str
    constraints: tuple[str, ...]
    evidence: tuple[str, ...]


def word_count(text: str) -> int:
    return len(text.split())


def review_problem_card(card: ProblemCard) -> list[str]:
    findings: list[str] = []

    if word_count(card.problem) < 9:
        findings.append("problem needs a specific workflow pain")
    if word_count(card.context) < 10:
        findings.append("context needs reader, data, or workflow details")
    if word_count(card.impact) < 8:
        findings.append("impact needs an honest observable improvement")
    if len(card.constraints) < 2:
        findings.append("include at least two constraints")
    if len(card.evidence) < 2:
        findings.append("include at least two evidence items")

    if any("real customer" in item.lower() for item in (*card.constraints, *card.evidence, card.context)):
        findings.append("replace real customer details with fictional or anonymized context")

    return findings


card = ProblemCard(
    project="Scope Planner",
    problem="New learners were choosing project ideas too large to finish in one study cycle.",
    context="A fictional mentor needs to review small Python project plans before implementation starts.",
    impact="The planner turns vague ideas into acceptance checks, risks, and next actions.",
    constraints=("local JSON only", "fictional project data", "no delivery-date guarantees"),
    evidence=("sample scope report", "tests for missing users and vague outcomes"),
)

print(review_problem_card(card))