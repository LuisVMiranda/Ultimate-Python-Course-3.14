import argparse
import json
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


PRIVATE_MARKERS = ("password", "secret", "token", "internal host", "real customer", "private repo")
UNSAFE_ACTIONS = ("publish automatically", "scan production", "scrape users", "disable auth")
INFLATED_CLAIMS = ("production-ready", "fully secure", "guarantees hiring", "certified", "approval")


@dataclass(frozen=True)
class ArchitectureNote:
    project_name: str
    audience: str
    purpose: str
    components: tuple[str, ...]
    data_flow: tuple[str, ...]
    tradeoffs: tuple[str, ...]
    failure_modes: tuple[str, ...]
    observability: str
    safety_boundary: str
    next_steps: tuple[str, ...]


def find_blocked_terms(text: str, blocked_terms: tuple[str, ...]) -> list[str]:
    lowered = text.lower()
    return [term for term in blocked_terms if term in lowered]


def combined_note_text(note: ArchitectureNote) -> str:
    return " ".join(
        [
            note.project_name,
            note.audience,
            note.purpose,
            " ".join(note.components),
            " ".join(note.data_flow),
            " ".join(note.tradeoffs),
            " ".join(note.failure_modes),
            note.observability,
            note.safety_boundary,
            " ".join(note.next_steps),
        ]
    )


def validate_note(note: ArchitectureNote) -> list[str]:
    issues: list[str] = []
    required_fields = {
        "project_name": note.project_name,
        "audience": note.audience,
        "purpose": note.purpose,
        "observability": note.observability,
        "safety_boundary": note.safety_boundary,
    }
    for field_name, value in required_fields.items():
        if not value.strip():
            issues.append(f"Missing {field_name}.")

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
    if len(note.next_steps) < 2:
        issues.append("Add at least two next steps.")

    combined = combined_note_text(note)
    lowered = combined.lower()
    if "fictional" not in lowered and "sanitized" not in lowered:
        issues.append("Note must say examples are fictional or sanitized.")
    if "status" not in note.observability.lower() and "issue" not in note.observability.lower():
        issues.append("Observability should mention status or issues.")
    if find_blocked_terms(combined, PRIVATE_MARKERS):
        issues.append("Remove private or credential-like details.")
    if find_blocked_terms(combined, UNSAFE_ACTIONS):
        issues.append("Remove unsafe live-system instructions.")
    if find_blocked_terms(combined, INFLATED_CLAIMS):
        issues.append("Remove inflated career, security, or production claims.")
    return issues


def note_status(note: ArchitectureNote) -> dict[str, object]:
    issues = validate_note(note)
    return {
        "project_name": note.project_name,
        "status": "ready" if not issues else "needs_revision",
        "issue_count": len(issues),
        "issues": issues,
    }


def render_markdown(notes: list[ArchitectureNote]) -> str:
    lines = [
        "# Architecture Explanation Notes",
        "",
        "Use these fictional notes to rehearse purpose, components, data flow, tradeoffs, and limits.",
        "",
    ]
    for note in notes:
        status = note_status(note)
        lines.extend(
            [
                f"## {note.project_name}",
                f"- Audience: {note.audience}",
                f"- Status: {status['status']}",
                f"- Purpose: {note.purpose}",
                "",
                "### Components",
            ]
        )
        lines.extend(f"- {component}" for component in note.components)
        lines.append("")
        lines.append("### Data Flow")
        lines.extend(f"{index}. {step}" for index, step in enumerate(note.data_flow, 1))
        lines.append("")
        lines.append("### Tradeoffs")
        lines.extend(f"- {tradeoff}" for tradeoff in note.tradeoffs)
        lines.append("")
        lines.append("### Failure Modes")
        lines.extend(f"- {failure_mode}" for failure_mode in note.failure_modes)
        lines.extend(
            [
                "",
                f"### Observability\n\n{note.observability}",
                "",
                f"### Safety Boundary\n\n{note.safety_boundary}",
                "",
                "### Next Steps",
            ]
        )
        lines.extend(f"- {step}" for step in note.next_steps)
        if status["issues"]:
            lines.append("")
            lines.append("### Review Issues")
            lines.extend(f"- {issue}" for issue in status["issues"])
        lines.append("")
    return "\n".join(lines)


def default_notes() -> list[ArchitectureNote]:
    return [
        ArchitectureNote(
            project_name="Fictional Portfolio Review Helper",
            audience="A technical interviewer reviewing a beginner Python portfolio project.",
            purpose="Reviews fictional project summaries and writes local architecture notes about evidence and limits.",
            components=("Input loader", "Validation rules", "Markdown renderer", "JSON report writer"),
            data_flow=(
                "Read local fictional project facts.",
                "Validate components, data flow, tradeoffs, and public-sharing boundaries.",
                "Write local Markdown notes and a JSON review report.",
            ),
            tradeoffs=(
                "Local output avoids accidental publishing but requires a manual sharing decision later.",
                "Simple validation is easy to test but cannot replace a full human architecture review.",
            ),
            failure_modes=(
                "Missing safety boundary produces a review issue.",
                "Unsupported production or security claims produce a review issue.",
            ),
            observability="The JSON report lists each note status, issue count, and review issues.",
            safety_boundary="Use fictional or sanitized project facts only; do not include credential values or non-public repository names.",
            next_steps=("Practice a spoken explanation.", "Add examples from another sanitized portfolio project."),
        )
    ]


def write_outputs(notes: list[ArchitectureNote], output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    markdown_path = output_dir / "architecture-notes.md"
    report_path = output_dir / "architecture-review-report.json"
    markdown_path.write_text(render_markdown(notes), encoding="utf-8")
    report = {
        "notes": [note_status(note) for note in notes],
        "source": "fictional local architecture explanation practice",
        "claim_boundary": "practice support only, not production, security, or hiring proof",
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return markdown_path, report_path


class ArchitectureNoteTests(unittest.TestCase):
    def test_clean_note_is_ready(self) -> None:
        note = default_notes()[0]
        self.assertEqual(validate_note(note), [])

    def test_note_requires_components(self) -> None:
        note = default_notes()[0]
        weak = ArchitectureNote(**{**asdict(note), "components": ("Renderer",)})
        self.assertIn("Name at least three components.", validate_note(weak))

    def test_private_marker_is_rejected(self) -> None:
        note = default_notes()[0]
        unsafe = ArchitectureNote(**{**asdict(note), "safety_boundary": "Use real customer token."})
        self.assertIn("Remove private or credential-like details.", validate_note(unsafe))

    def test_unsafe_action_is_rejected(self) -> None:
        note = default_notes()[0]
        unsafe = ArchitectureNote(**{**asdict(note), "next_steps": ("Publish automatically to a public site.", "Review later.")})
        self.assertIn("Remove unsafe live-system instructions.", validate_note(unsafe))

    def test_inflated_claim_is_rejected(self) -> None:
        note = default_notes()[0]
        inflated = ArchitectureNote(**{**asdict(note), "purpose": "This production-ready helper guarantees hiring after one practice session."})
        self.assertIn("Remove inflated career, security, or production claims.", validate_note(inflated))


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate local architecture explanation notes.")
    parser.add_argument("--test", action="store_true", help="Run deterministic tests instead of writing files.")
    parser.add_argument(
        "--output-dir",
        default="generated/month10-career-architecture-notes",
        help="Local folder for generated architecture artifacts.",
    )
    args = parser.parse_args()

    if args.test:
        unittest.main(argv=["architecture-note-tests"], exit=False)
        return

    markdown_path, report_path = write_outputs(default_notes(), Path(args.output_dir))
    print(f"Wrote {markdown_path}")
    print(f"Wrote {report_path}")


if __name__ == "__main__":
    main()