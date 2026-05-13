from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    area: str
    observation: str
    recommendation: str


def redact_local_path(text: str, project_root: Path) -> str:
    root_text = str(project_root)
    return text.replace(root_text, "<project-root>")


def build_safe_report(findings: list[Finding], project_root: Path) -> str:
    if not findings:
        raise ValueError("at least one finding is required")
    lines = [
        "Performance Report",
        "==================",
        "Workload: fictional support-ticket report with 5,000 local rows.",
        "Limit: measurements are local observations from one development machine.",
        "",
    ]
    for index, finding in enumerate(findings, start=1):
        observation = redact_local_path(finding.observation, project_root)
        lines.extend(
            [
                f"{index}. Area: {finding.area}",
                f"   Observation: {observation}",
                f"   Recommendation: {finding.recommendation}",
            ]
        )
    return "\n".join(lines)


def main() -> None:
    root = Path.cwd()
    findings = [
        Finding(
            area="status summary",
            observation=f"{root}\\support_report.py:41 used the highest cumulative time",
            recommendation="measure a dictionary-based grouping refactor next",
        )
    ]
    print(build_safe_report(findings, root))


if __name__ == "__main__":
    main()