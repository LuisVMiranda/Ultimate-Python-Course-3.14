from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DependencySignal:
    name: str
    source: str
    signal: str
    reviewer_question: str


def classify_dependency_line(line: str) -> DependencySignal | None:
    cleaned = line.strip()
    if not cleaned or cleaned.startswith("#"):
        return None

    if " @ " in cleaned or "://" in cleaned:
        name = cleaned.split("@", 1)[0].strip() or "unknown"
        return DependencySignal(
            name=name,
            source="direct_reference",
            signal="source_review_needed",
            reviewer_question="Is this URL, path, or VCS source approved for this project?",
        )

    operators = ["==", "~=", ">=", "<=", ">", "<"]
    for operator in operators:
        if operator in cleaned:
            name = cleaned.split(operator, 1)[0].strip()
            return DependencySignal(
                name=name,
                source="version_specifier",
                signal="version_policy_review",
                reviewer_question="Does this version policy match the team's update and lockfile rules?",
            )

    return DependencySignal(
        name=cleaned,
        source="bare_name",
        signal="unpinned_dependency_review",
        reviewer_question="Should this dependency be pinned or resolved through a lockfile?",
    )


sample_lines = [
    "requests==2.32.0",
    "internal-client @ https://packages.example.invalid/internal-client-1.0.tar.gz",
    "flask",
    "# development note",
]

for line in sample_lines:
    signal = classify_dependency_line(line)
    if signal is not None:
        print(signal)