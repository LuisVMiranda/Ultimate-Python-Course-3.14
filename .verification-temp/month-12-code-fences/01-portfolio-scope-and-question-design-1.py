from __future__ import annotations

from dataclasses import dataclass


PRIVATE_TERMS = ("name", "email", "phone", "address", "comment", "ssn")


@dataclass(frozen=True)
class PortfolioQuestion:
    audience: str
    decision: str
    primary_metric: str
    data_boundary: str
    limitation: str


def contains_private_terms(text: str) -> bool:
    lowered = text.lower()
    return any(term in lowered for term in PRIVATE_TERMS)


def validate_question(question: PortfolioQuestion) -> None:
    fields = [
        question.audience,
        question.decision,
        question.primary_metric,
        question.data_boundary,
        question.limitation,
    ]
    if any(not value.strip() for value in fields):
        raise ValueError("Every portfolio question field must be filled.")
    if contains_private_terms(" ".join(fields)):
        raise ValueError("The portfolio question depends on private-looking data.")
    if "decide" not in question.decision.lower() and "prioritize" not in question.decision.lower():
        raise ValueError("The decision should name an action such as decide or prioritize.")


def describe_question(question: PortfolioQuestion) -> str:
    validate_question(question)
    return (
        f"Audience: {question.audience}\n"
        f"Decision: {question.decision}\n"
        f"Metric: {question.primary_metric}\n"
        f"Boundary: {question.data_boundary}\n"
        f"Limitation: {question.limitation}"
    )


candidate = PortfolioQuestion(
    audience="Customer success manager",
    decision="Prioritize which segment needs retention review next month",
    primary_metric="retention risk score",
    data_boundary="Synthetic account-level records with no personal identifiers",
    limitation="The project identifies review priorities, not causal proof.",
)

print(describe_question(candidate))
