from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ToolkitRequirement:
    name: str
    user_value: str
    safety_rule: str
    proof_needed: str


def summarize_requirements(requirements: tuple[ToolkitRequirement, ...]) -> list[str]:
    summary: list[str] = []
    for requirement in requirements:
        summary.append(
            f"{requirement.name}: {requirement.user_value} | "
            f"safety={requirement.safety_rule} | proof={requirement.proof_needed}"
        )
    return summary


def main() -> None:
    requirements = (
        ToolkitRequirement(
            name="dry-run planning",
            user_value="teammates can review changes before applying them",
            safety_rule="default mode must not mutate files",
            proof_needed="test dry-run leaves generated files in place",
        ),
        ToolkitRequirement(
            name="workspace boundary",
            user_value="the tool only works inside an approved project folder",
            safety_rule="reject filesystem roots and outside paths",
            proof_needed="test outside path returns blocked status",
        ),
        ToolkitRequirement(
            name="run evidence",
            user_value="operators can explain what happened after each run",
            safety_rule="report only safe metadata, not private file contents",
            proof_needed="test JSON schema and redacted display paths",
        ),
    )
    for line in summarize_requirements(requirements):
        print(line)


if __name__ == "__main__":
    main()