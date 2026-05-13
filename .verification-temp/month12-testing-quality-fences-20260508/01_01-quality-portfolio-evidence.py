from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EvidenceItem:
    name: str
    command: str
    covers: str
    limitation: str
    public_safe: bool


def summarize_evidence(items: list[EvidenceItem]) -> str:
    if not items:
        raise ValueError("at least one evidence item is required")

    lines = ["Quality Evidence", "================"]
    for item in items:
        if not item.public_safe:
            raise ValueError(f"{item.name} is not safe for a public portfolio")
        lines.append(f"- {item.name}: run `{item.command}`")
        lines.append(f"  Covers: {item.covers}")
        lines.append(f"  Still limited by: {item.limitation}")
    return "\n".join(lines)


def sample_evidence() -> list[EvidenceItem]:
    return [
        EvidenceItem(
            name="unit tests",
            command="python -m pytest tests",
            covers="pricing rules, invalid quantities, and receipt formatting",
            limitation="does not prove the command-line interface is pleasant",
            public_safe=True,
        ),
        EvidenceItem(
            name="local quality gate",
            command="python tools/quality_gate.py",
            covers="compile checks and test command ordering",
            limitation="does not replace code review",
            public_safe=True,
        ),
    ]


if __name__ == "__main__":
    print(summarize_evidence(sample_evidence()))