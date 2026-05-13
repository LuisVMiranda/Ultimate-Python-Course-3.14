# Local Architecture Note Builder With Python

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Represent architecture explanation notes as structured Python data.
- Validate notes for completeness, safety, and honest claims.
- Generate a local Markdown architecture explanation.
- Keep portfolio architecture practice away from secrets, private systems, and live publishing.

## 🧠 Layman Explanation

An architecture note builder is a checklist assistant. It asks for the system's purpose, audience, components, data flow, tradeoffs, failure modes, and boundaries. Then it checks whether the explanation is clear enough to review.

> Key mental model: architecture notes are not decoration; they are a way to prove you understand your own design choices.

## 🌍 Why This Matters

Many learners can write code but struggle to explain how the parts fit together. A local builder gives you a repeatable way to practice system explanations before interviews, README updates, or portfolio reviews.

| Note Field | Why It Matters | Weak Example |
|---|---|---|
| Purpose | Explains the user goal | "It helps." |
| Components | Shows responsibility boundaries | "The code." |
| Data flow | Tracks source to output | "Data goes through." |
| Tradeoffs | Shows judgment | "It is best." |
| Safety boundary | Protects privacy | "Uses real client data." |

## 📚 Concept Walkthrough

The builder should:

1. Store notes with explicit fields.
2. Validate missing or vague sections.
3. Block private markers and unsafe public details.
4. Render a human-readable Markdown note.
5. Keep output local so the learner can review before sharing.

This is career practice, not an architecture certification tool. Its job is to make weak explanations visible.

## 💻 Code Example

```python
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
```

The builder writes a local file. It does not inspect a real codebase, publish notes, connect to accounts, or prove production readiness.

## ⚠️ Common Mistakes

- Writing architecture notes from private employer systems.
- Listing components without data flow.
- Claiming full security or production readiness from a small validator.
- Forgetting failure modes and next steps.
- Publishing generated notes before reviewing them.

## 💡 Reminder

The builder should make your explanation reviewable before it becomes public.

## 🧼 Clean-Code Lens

- Use a dataclass so required architecture fields are explicit.
- Keep validation separate from Markdown rendering.
- Store blocked terms in clear constants.
- Write to a local generated folder by default.
- Treat generated notes as draft artifacts that need human review.

## 🧪 Practice Tasks

1. Add a second fictional architecture note.
2. Make the validator reject an empty `safety_boundary`.
3. Add a review issue when fewer than two next steps are present.
4. Explain why the builder should not publish automatically.
5. Write one tradeoff for local files versus a web dashboard.

## ✅ Knowledge Check

1. Why does the builder use explicit fields instead of one paragraph?
2. What does the validator check before rendering the note?
3. Why does the example require fictional or sanitized facts?
4. What is the benefit of separating validation from rendering?
5. Why should generated architecture notes be reviewed before sharing?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: completeness, review, consistent structure
END

QUESTION 2
BEGIN
  CONSIDER: purpose, components, data flow, tradeoffs, safety
END

QUESTION 3
BEGIN
  WATCH: privacy, secrets, employer details, public artifact
END

QUESTION 4
BEGIN
  CONSIDER: testability, responsibility, clearer changes
END

QUESTION 5
BEGIN
  CONSIDER: draft status, overclaims, private details, accuracy
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: String Methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)

## 🧭 Takeaways

- Structured architecture notes make system explanations easier to practice.
- Validation protects against vague, unsafe, and overconfident explanations.
- Local generated files are enough for this beginner career workflow.
- Architecture notes support interview preparation; they do not certify the system.
