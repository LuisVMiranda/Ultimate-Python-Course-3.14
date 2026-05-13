# 05 - Local Portfolio Index Generator with Python

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Generate a small static portfolio index from structured Python data.
- Escape text before inserting it into HTML.
- Write local output under a predictable generated folder.
- Create a JSON report that summarizes validation findings.
- Explain why generated portfolio files still need human review.

## 🧠 Layman Explanation

A generator is a careful copier. You give it organized facts, and it writes a page in a repeatable format.

This is safer than hand-editing the same details in many places, but it also means the input data must be reviewed. Bad claims in the data become bad claims on the page.

> Mental model: a generator improves consistency; it does not make weak content strong.

## 🌍 Why This Matters

Small portfolio pages often start as handwritten HTML. That is fine, but Python can help when you want repeatable project cards, local reports, and validation before sharing.

| Generator Step | Professional Habit | Risk Controlled |
|---|---|---|
| Structured data | Clear project facts | Missing context |
| Validation | Findings before output | Unsafe public content |
| HTML escaping | Treat text as text | Accidental markup injection |
| Generated folder | Predictable output | Scattered files |

## 📚 Concept Walkthrough

| Term | Meaning | Portfolio Use |
|---|---|---|
| Static page | HTML file that does not need a backend app | Simple portfolio homepage |
| Escaping | Converting special characters to safe text | Prevents text from becoming markup |
| Generated output | File written by the script | Easy to recreate |
| Report | Machine-readable summary | Supports review and debugging |

This lesson writes local files only. It does not deploy, upload, publish, or contact a hosting service.

## 💻 Code Example

Run this script from a practice folder. It writes output under `generated/month06-portfolio-index/`.

```python
from dataclasses import dataclass
from pathlib import Path
import html
import json


OUTPUT_DIR = Path("generated/month06-portfolio-index")


@dataclass(frozen=True)
class ProjectCard:
    title: str
    summary: str
    evidence: tuple[str, ...]
    limitation: str


def render_project(card: ProjectCard) -> str:
    evidence_items = "\n".join(f"<li>{html.escape(item)}</li>" for item in card.evidence)
    return f"""
    <article>
      <h2>{html.escape(card.title)}</h2>
      <p>{html.escape(card.summary)}</p>
      <h3>Evidence</h3>
      <ul>
        {evidence_items}
      </ul>
      <p><strong>Current limitation:</strong> {html.escape(card.limitation)}</p>
    </article>
    """


def render_page(projects: tuple[ProjectCard, ...]) -> str:
    project_html = "\n".join(render_project(project) for project in projects)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Fictional Python Portfolio</title>
</head>
<body>
  <main>
    <h1>Fictional Python Portfolio</h1>
    <p>Draft portfolio index for mentor feedback. All examples use fictional data.</p>
    <section id="projects">
      {project_html}
    </section>
  </main>
</body>
</html>
"""


def validate_projects(projects: tuple[ProjectCard, ...]) -> list[str]:
    findings: list[str] = []
    if not projects:
        findings.append("Add at least one project card.")
    for project in projects:
        if len(project.summary.split()) < 10:
            findings.append(f"{project.title}: summary needs more context.")
        if len(project.evidence) < 2:
            findings.append(f"{project.title}: include at least two evidence items.")
        if not project.limitation.strip():
            findings.append(f"{project.title}: include one current limitation.")
    return findings


def write_portfolio(output_dir: Path, projects: tuple[ProjectCard, ...]) -> None:
    findings = validate_projects(projects)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "index.html").write_text(render_page(projects), encoding="utf-8")
    report = {"ready_for_review": not findings, "findings": findings, "project_count": len(projects)}
    (output_dir / "portfolio-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


sample_projects = (
    ProjectCard(
        title="Learning Log Validator",
        summary="Checks fictional study entries before saving a local JSON learning report.",
        evidence=("README setup instructions", "unit tests for empty topics and negative minutes"),
        limitation="Local file workflow only; no accounts or synchronization.",
    ),
)

write_portfolio(OUTPUT_DIR, sample_projects)
print(f"Wrote {OUTPUT_DIR / 'index.html'}")
```

The key safety detail is `html.escape()`. Text from data should be treated as text, not as trusted HTML.

## ⚠️ Common Mistakes

- Building HTML by inserting unescaped text.
- Writing generated files across the workspace.
- Forgetting the JSON report.
- Using the generated page as proof that project claims are true.
- Publishing fictional practice content as if it were real experience.

## 💡 Reminder

Generate repeatable files, then review the content like any other public portfolio material.

## 🧼 Clean-Code Lens

- Keep rendering, validation, and file writing separate.
- Use `Path` for local output paths.
- Escape all text that becomes HTML.
- Keep generated output under a predictable folder.
- Write a report that a test or reviewer can inspect.

## 🧪 Practice Tasks

1. Add a `status` field to `ProjectCard`.
2. Add validation that rejects empty titles.
3. Add a "Next step" paragraph to each project.
4. Add a second fictional project card.
5. Explain why escaping matters even for local drafts.

## ✅ Knowledge Check

1. What does a static portfolio generator create?
2. Why should text be escaped before writing HTML?
3. Why should generated output stay under `generated/`?
4. What is the purpose of `portfolio-report.json`?
5. What does this generator not prove?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: index.html, local page, structured project data
END

QUESTION 2
BEGIN
  CONSIDER: special characters, text not markup, safer rendering
END

QUESTION 3
BEGIN
  CONSIDER: predictable output, cleanup, privacy boundary
END

QUESTION 4
BEGIN
  CONSIDER: findings, project count, ready flag, review support
END

QUESTION 5
BEGIN
  CONSIDER: job readiness, approval, deployment, truth of claims
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: html](https://docs.python.org/3.14/library/html.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)

## 🧭 Takeaways

- A local generator can make portfolio pages consistent and reviewable.
- Escaping text is a basic safety habit when generating HTML.
- Generated output still needs human review before publication.

