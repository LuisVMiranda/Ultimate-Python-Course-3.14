from dataclasses import dataclass


INFLATED_CLAIMS = ("production-ready", "guarantees hiring", "enterprise-grade", "security approved")


@dataclass(frozen=True)
class SystemSummary:
    name: str
    audience: str
    purpose: str
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    out_of_scope: tuple[str, ...]


def review_summary(summary: SystemSummary) -> list[str]:
    issues: list[str] = []
    combined = " ".join(
        [
            summary.name,
            summary.audience,
            summary.purpose,
            " ".join(summary.inputs),
            " ".join(summary.outputs),
            " ".join(summary.out_of_scope),
        ]
    ).lower()

    if len(summary.purpose.split()) < 8:
        issues.append("Explain the purpose with more context.")
    if not summary.inputs:
        issues.append("Name at least one input.")
    if not summary.outputs:
        issues.append("Name at least one output.")
    if not summary.out_of_scope:
        issues.append("Name what the system does not cover.")
    if any(claim in combined for claim in INFLATED_CLAIMS):
        issues.append("Remove inflated claims.")
    return issues


demo = SystemSummary(
    name="Fictional Study Planner",
    audience="A beginner reviewer who wants to understand the project quickly.",
    purpose="Organizes fictional weekly study tasks and produces a local progress summary.",
    inputs=("fictional task titles", "estimated minutes", "completion status"),
    outputs=("local Markdown summary", "JSON review report"),
    out_of_scope=("real calendars", "account login", "production scheduling"),
)

print(review_summary(demo))