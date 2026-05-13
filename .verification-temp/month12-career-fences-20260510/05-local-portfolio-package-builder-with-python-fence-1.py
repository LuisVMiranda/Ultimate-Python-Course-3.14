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