# Local Portfolio Package Builder With Python

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a local portfolio package builder.
- Render Markdown and JSON review artifacts from structured data.
- Validate project count, evidence, privacy, and honest claim boundaries.
- Keep generated career materials local until reviewed.

## 🧠 Layman Explanation

The package builder is a careful assistant. You give it organized, fictional or sanitized portfolio facts. It checks for obvious problems and writes local files that you can read before deciding what belongs in public.

> Key mental model: generation is preparation; human review is the publishing gate.

## 🌍 Why This Matters

A final portfolio package combines many skills from the course: data modeling, text rendering, validation, file output, tests, and privacy-aware writing. It also models a professional habit: automate repeatable preparation, but keep high-stakes public decisions human.

| Builder Part | Engineering Skill | Career Skill |
|---|---|---|
| Dataclasses | Structured data | Clear project evidence |
| Validation | Correctness checks | Honest readiness review |
| Markdown rendering | Text generation | Portfolio package draft |
| JSON report | Machine-readable status | Repeatable self-review |
| Local output | Safe filesystem use | Human review before sharing |

## 📚 Concept Walkthrough

The builder should:

1. Define projects and the package profile.
2. Validate minimum evidence and documentation.
3. Reject private markers, unsafe actions, and inflated claims.
4. Render a Markdown package.
5. Render a JSON report.
6. Avoid live services, account updates, shell commands, and automatic applications.

## 💻 Code Example

```python
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PortfolioProject:
    title: str
    summary: str
    evidence: tuple[str, ...]
    limitation: str


def validate_project(project: PortfolioProject) -> list[str]:
    issues: list[str] = []
    if len(project.summary.split()) < 8:
        issues.append(f"{project.title}: summary needs more context.")
    if len(project.evidence) < 3:
        issues.append(f"{project.title}: add at least three evidence artifacts.")
    if "not" not in project.limitation.lower():
        issues.append(f"{project.title}: limitation must be explicit.")
    return issues


def render_package(projects: list[PortfolioProject]) -> str:
    lines = ["# Local Portfolio Package", "", "Use this draft for human review before sharing.", ""]
    for project in projects:
        lines.extend(
            [
                f"## {project.title}",
                project.summary,
                "",
                "### Evidence",
            ]
        )
        lines.extend(f"- {item}" for item in project.evidence)
        lines.extend(["", f"### Limitation\n\n{project.limitation}", ""])
    return "\n".join(lines)


def write_package(projects: list[PortfolioProject], output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    package_path = output_dir / "portfolio-package.md"
    report_path = output_dir / "portfolio-review-report.json"
    issues = [issue for project in projects for issue in validate_project(project)]
    package_path.write_text(render_package(projects), encoding="utf-8")
    report_path.write_text(json.dumps({"issue_count": len(issues), "issues": issues}, indent=2), encoding="utf-8")
    return package_path


sample_projects = [
    PortfolioProject(
        title="Fictional CSV Reconciliation Tool",
        summary="A local practice tool that compares fictional CSV records and reports mismatches clearly.",
        evidence=("README", "unit tests", "sample output"),
        limitation="Not connected to real financial accounts or customer data.",
    )
]

print(write_package(sample_projects, Path("generated/month12-builder-preview")))
```

## ⚠️ Common Mistakes

- Writing generated files straight into a public website folder.
- Generating only Markdown without a review report.
- Allowing one weak project to represent the whole portfolio.
- Forgetting to test validation rules.
- Treating local generation as public approval.

## 💡 Reminder

The builder should make review easier, not faster than your judgment.

## 🧼 Clean-Code Lens

- Keep validation, rendering, and writing in separate functions.
- Use `Path.mkdir(parents=True, exist_ok=True)` for predictable local output.
- Write text with `encoding="utf-8"`.
- Keep generated artifacts under a clear `generated/` directory.
- Return structured issue lists so tests can assert exact behavior.

## 🧪 Practice Tasks

1. Add a second project to `sample_projects`.
2. Add a `role_focus` field to the generated package.
3. Add validation that each project title has at least three words.
4. Write a JSON report field named `ready_for_human_review`.
5. Delete or ignore generated preview files after reviewing them.

## ✅ Knowledge Check

1. Why does the builder write local files instead of publishing directly?
2. What does `validate_project()` check?
3. Why is a JSON report useful beside a Markdown package?
4. What does `encoding="utf-8"` protect?
5. Why should validation, rendering, and writing be separate functions?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  WATCH: privacy, human review, public-account safety
END

QUESTION 2
BEGIN
  CONSIDER: summary length, evidence count, explicit limitation
END

QUESTION 3
BEGIN
  CONSIDER: machine-readable status, tests, repeatable review
END

QUESTION 4
BEGIN
  WATCH: consistent text encoding, emojis, non-ASCII names if present
END

QUESTION 5
BEGIN
  CONSIDER: testability, clarity, lower complexity
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [GitHub Docs: Writing on GitHub](https://docs.github.com/en/get-started/writing-on-github)

## 🧭 Takeaways

- A local package builder combines career writing with real Python engineering.
- Validation protects portfolio quality before sharing.
- Markdown supports human review; JSON supports repeatable checks.
- Public sharing should remain a deliberate human decision.
