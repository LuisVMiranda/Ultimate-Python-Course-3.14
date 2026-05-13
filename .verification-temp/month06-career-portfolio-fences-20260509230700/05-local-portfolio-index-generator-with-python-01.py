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