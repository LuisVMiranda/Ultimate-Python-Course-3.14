# Architecture Explanation Notes Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local architecture explanation note generator.
- Validate architecture notes for completeness, privacy, and honest claims.
- Generate Markdown and JSON review artifacts with Python.
- Run deterministic tests for clean, weak, unsafe, and inflated architecture notes.

## 🧠 Layman Explanation

This capstone is your system explanation rehearsal room. You describe a fictional project, the program checks whether the explanation covers the important parts, and it writes local notes you can use for interview practice.

> Key mental model: architecture notes do not prove the system is advanced; they prove you can explain what exists, what is missing, and what you would improve next.

## 🌍 Why This Matters

Junior developers are often evaluated on communication as much as code. A clear architecture explanation shows that you can connect user needs, Python modules, data flow, failure modes, tests, security boundaries, performance limits, and next steps. This capstone creates visible evidence of that communication habit while staying local and fictional.

| Capstone Part | Professional Habit | Safety Boundary |
|---|---|---|
| Structured note | Explains purpose and parts | Uses fictional or sanitized facts. |
| Validation | Finds gaps before sharing | Rejects private markers. |
| Markdown output | Supports human review | Writes local files only. |
| JSON report | Supports repeatable checks | Avoids secrets and live systems. |
| Tests | Protects core behavior | Does not claim production approval. |

## 📚 Concept Walkthrough

The generator will:

1. Define each architecture note as a dataclass.
2. Validate purpose, audience, components, data flow, tradeoffs, failure modes, safety boundary, and next steps.
3. Reject private markers, live-system instructions, and inflated claims.
4. Render a Markdown note for spoken practice.
5. Render a JSON report for review status.
6. Run `unittest` checks when called with `--test`.

The capstone is intentionally local. The learner can review, edit, and decide what belongs in a public portfolio later.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Treating architecture notes as proof that a project is production-ready.
- Including private repository names, tokens, real customer examples, or internal hosts.
- Leaving out failure modes because they feel negative.
- Discussing performance without naming scope or measurement limits.
- Publishing generated notes before a human review.

## 💡 Reminder

The capstone is strongest when it helps you explain both the design and the limits of the design.

## 🧼 Clean-Code Lens

- Keep validation, rendering, output writing, and tests in separate functions.
- Use deterministic default notes so tests remain predictable.
- Write generated artifacts to a local `generated/` folder.
- Check blocked terms across all learner-visible fields.
- Use `unittest` for repeatable behavior checks.

## 🧪 Practice Tasks

1. Add a second fictional project note about a local task planner.
2. Add validation for an empty `observability` field.
3. Add a Markdown section named `Questions To Practice Out Loud`.
4. Run the capstone with `--test` and explain one assertion.
5. Write a limitation statement for the generated architecture notes.

## ✅ Knowledge Check

1. What files does the capstone generate in normal mode?
2. Why does the validator require at least three components?
3. Why should architecture notes include failure modes?
4. What does `--test` change about the program behavior?
5. Why is "practice support only" a better claim than "production-ready"?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: Markdown notes, JSON report, local generated folder
END

QUESTION 2
BEGIN
  CONSIDER: meaningful responsibilities, not one vague blob
END

QUESTION 3
BEGIN
  CONSIDER: reliability, debugging, honest limits
END

QUESTION 4
BEGIN
  CONSIDER: runs unittest, avoids artifact-writing goal, deterministic checks
END

QUESTION 5
BEGIN
  WATCH: overclaiming, scope, evidence, public trust
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Architecture notes should explain purpose, components, data flow, tradeoffs, failure modes, and limits.
- Validation keeps public career artifacts safer and more honest.
- Local generated notes support interview practice; they do not certify production readiness.
- Tests protect the note generator's behavior and make future edits safer.
