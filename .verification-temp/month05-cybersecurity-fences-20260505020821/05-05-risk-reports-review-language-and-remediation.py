from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class DependencyFinding:
    label: str
    package: str
    severity: str
    evidence: str
    impact: str
    next_step: str


def redact_source(text: str) -> str:
    redacted = text
    for marker in ["token=", "password=", "api_key="]:
        if marker in redacted:
            before, after = redacted.split(marker, 1)
            tail = after.split("&", 1)
            suffix = "" if len(tail) == 1 else "&" + tail[1]
            redacted = before + marker + "[REDACTED]" + suffix
    return redacted.replace("https://packages.example.invalid/private/", "https://packages.example.invalid/[PRIVATE]/")


def build_report(findings: list[DependencyFinding]) -> dict[str, object]:
    severity_order = {"high": 0, "medium": 1, "low": 2}
    sorted_findings = sorted(findings, key=lambda item: (severity_order.get(item.severity, 9), item.package))
    return {
        "generated_by": "training-dependency-risk-reporter",
        "scope_note": "Approved local dependency files only; findings are review prompts, not proof of compromise.",
        "summary": {
            "findings": len(sorted_findings),
            "high": sum(1 for item in sorted_findings if item.severity == "high"),
            "medium": sum(1 for item in sorted_findings if item.severity == "medium"),
            "low": sum(1 for item in sorted_findings if item.severity == "low"),
        },
        "findings": [asdict(item) for item in sorted_findings],
    }


def write_markdown_report(payload: dict[str, object], output_path: Path) -> None:
    summary = payload["summary"]
    findings = payload["findings"]
    if not isinstance(summary, dict) or not isinstance(findings, list):
        raise TypeError("report payload has invalid shape")

    lines = [
        "# Dependency Risk Report",
        "",
        str(payload["scope_note"]),
        "",
        "## Summary",
        "",
        f"- Findings: {summary['findings']}",
        f"- High: {summary['high']}",
        f"- Medium: {summary['medium']}",
        f"- Low: {summary['low']}",
        "",
        "## Findings",
        "",
    ]
    for finding in findings:
        if isinstance(finding, dict):
            lines.append(f"- `{finding['severity']}` `{finding['label']}` `{finding['package']}`: {redact_source(finding['evidence'])} Next: {finding['next_step']}")
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


sample = [
    DependencyFinding(
        "direct_reference_review",
        "internal-client",
        "high",
        "source=https://packages.example.invalid/private/internal-client.tar.gz?token=abc",
        "Direct source needs approval and integrity evidence.",
        "Confirm private index policy and replace tokenized URL.",
    ),
    DependencyFinding(
        "unpinned_dependency_review",
        "rich",
        "medium",
        "rich has no visible version specifier",
        "Install can resolve differently over time.",
        "Confirm lockfile or add a documented version policy.",
    ),
]

report = build_report(sample)
workspace = Path(".verification-temp/cyber-month05-reporting")
workspace.mkdir(parents=True, exist_ok=True)
(workspace / "dependency-risk-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
write_markdown_report(report, workspace / "dependency-risk-report.md")
print((workspace / "dependency-risk-report.md").read_text(encoding="utf-8").splitlines()[0])