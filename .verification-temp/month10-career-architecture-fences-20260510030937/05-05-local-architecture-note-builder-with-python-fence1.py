from dataclasses import dataclass
from pathlib import Path


PRIVATE_MARKERS = ("password", "secret", "token", "internal host", "real customer")
INFLATED_CLAIMS = ("production-ready", "fully secure", "guarantees hiring", "approval")


@dataclass(frozen=True)
class ArchitectureNote:
    project_name: str
    audience: str
    purpose: str
    components: tuple[str, ...]
    data_flow: tuple[str, ...]
    tradeoffs: tuple[str, ...]
    failure_modes: tuple[str, ...]
    safety_boundary: str
    next_steps: tuple[str, ...]


def validate_note(note: ArchitectureNote) -> list[str]:
    issues: list[str] = []
    combined = " ".join(
        [
            note.project_name,
            note.audience,
            note.purpose,
            " ".join(note.components),
            " ".join(note.data_flow),
            " ".join(note.tradeoffs),
            " ".join(note.failure_modes),
            note.safety_boundary,
            " ".join(note.next_steps),
        ]
    ).lower()

    if len(note.purpose.split()) < 8:
        issues.append("Explain the purpose with more context.")
    if len(note.components) < 3:
        issues.append("Name at least three components.")
    if len(note.data_flow) < 3:
        issues.append("Describe data flow from source to output.")
    if not note.tradeoffs:
        issues.append("Add at least one tradeoff.")
    if not note.failure_modes:
        issues.append("Add at least one failure mode.")
    if "fictional" not in combined and "sanitized" not in combined:
        issues.append("Say that examples are fictional or sanitized.")
    if any(marker in combined for marker in PRIVATE_MARKERS):
        issues.append("Remove private or credential-like details.")
    if any(claim in combined for claim in INFLATED_CLAIMS):
        issues.append("Remove inflated career, security, or production claims.")
    return issues


def render_note(note: ArchitectureNote) -> str:
    issues = validate_note(note)
    status = "ready" if not issues else "needs revision"
    lines = [
        f"# {note.project_name} Architecture Notes",
        "",
        f"- Audience: {note.audience}",
        f"- Status: {status}",
        f"- Purpose: {note.purpose}",
        "",
        "## Components",
    ]
    lines.extend(f"- {component}" for component in note.components)
    lines.append("")
    lines.append("## Data Flow")
    lines.extend(f"{index}. {step}" for index, step in enumerate(note.data_flow, 1))
    lines.append("")
    lines.append("## Tradeoffs")
    lines.extend(f"- {tradeoff}" for tradeoff in note.tradeoffs)
    lines.append("")
    lines.append("## Failure Modes")
    lines.extend(f"- {failure_mode}" for failure_mode in note.failure_modes)
    lines.append("")
    lines.append(f"## Safety Boundary\n\n{note.safety_boundary}\n")
    lines.append("## Next Steps")
    lines.extend(f"- {step}" for step in note.next_steps)
    if issues:
        lines.append("")
        lines.append("## Review Issues")
        lines.extend(f"- {issue}" for issue in issues)
    return "\n".join(lines)


if __name__ == "__main__":
    output_dir = Path("generated/month10-architecture-builder")
    output_dir.mkdir(parents=True, exist_ok=True)
    note = ArchitectureNote(
        project_name="Fictional Portfolio Review Helper",
        audience="A technical interviewer reviewing a beginner Python portfolio project.",
        purpose="Reviews fictional project summaries and writes local notes about evidence and limits.",
        components=("Input loader", "Validation rules", "Markdown renderer"),
        data_flow=(
            "Read local fictional project facts.",
            "Validate evidence, safety boundaries, and claim wording.",
            "Write local Markdown notes for human review.",
        ),
        tradeoffs=("Local files are safer for practice but require manual sharing later.",),
        failure_modes=("Missing safety boundary produces a review issue.",),
        safety_boundary="Use fictional or sanitized project facts only.",
        next_steps=("Add more validation cases.", "Practice a spoken explanation."),
    )
    output_path = output_dir / "architecture-notes.md"
    output_path.write_text(render_note(note), encoding="utf-8")
    print(output_path)