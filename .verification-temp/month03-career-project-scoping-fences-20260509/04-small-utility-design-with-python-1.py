from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SmallUtility:
    name: str
    audience: str
    workflow: str
    outputs: tuple[str, ...]
    limits: tuple[str, ...]


def validate_project(project: SmallUtility) -> list[str]:
    issues: list[str] = []
    if len(project.outputs) == 0:
        issues.append("At least one output is required.")
    if len(project.outputs) > 3:
        issues.append("Too many outputs for a first version.")
    if not project.limits:
        issues.append("At least one project limit is required.")
    if "fictional" not in " ".join(project.limits).lower():
        issues.append("Limits should mention fictional data.")
    return issues


def format_scope_brief(project: SmallUtility, issues: list[str]) -> str:
    output_lines = "\n".join(f"- {item}" for item in project.outputs)
    limit_lines = "\n".join(f"- {item}" for item in project.limits)
    issue_lines = "\n".join(f"- {item}" for item in issues) or "- No blocking issues found."
    return (
        f"# {project.name} Scope Brief\n\n"
        f"## Audience\n\n{project.audience}\n\n"
        f"## Workflow\n\n{project.workflow}\n\n"
        f"## Outputs\n\n{output_lines}\n\n"
        f"## Limits\n\n{limit_lines}\n\n"
        f"## Review Issues\n\n{issue_lines}\n"
    )


def write_scope_pack(output_dir: Path, markdown: str) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "scope-brief.md"
    target.write_text(markdown, encoding="utf-8")
    return target


project = SmallUtility(
    name="Practice Summary Helper",
    audience="beginner Python learners",
    workflow="Turn local fictional practice entries into a weekly Markdown summary.",
    outputs=("Markdown scope brief", "weekly summary draft"),
    limits=("Fictional data only", "No accounts", "No cloud sync"),
)

issues = validate_project(project)
brief = format_scope_brief(project, issues)
path = write_scope_pack(Path("generated/month03-small-utility-design"), brief)
print(path)