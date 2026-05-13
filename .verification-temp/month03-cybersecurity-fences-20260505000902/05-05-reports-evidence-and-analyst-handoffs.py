from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Anomaly:
    rule: str
    subject: str
    count: int
    threshold: int
    message: str


@dataclass(frozen=True)
class ReportSummary:
    files_reviewed: int
    events_parsed: int
    parse_issues: int
    anomalies_found: int


def build_report_payload(summary: ReportSummary, anomalies: list[Anomaly]) -> dict[str, object]:
    return {
        "generated_by": "training-auth-log-summarizer",
        "scope_note": "Local approved log fixtures only; anomalies are review signals, not verdicts.",
        "summary": asdict(summary),
        "findings": [asdict(anomaly) for anomaly in anomalies],
        "recommended_next_steps": [
            "Review source systems before making conclusions.",
            "Check whether shared networks, VPNs, or training activity explain the pattern.",
            "Avoid sharing raw logs unless the reviewer has a need to know.",
        ],
    }


def write_json_report(payload: dict[str, object], destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def write_markdown_report(payload: dict[str, object], destination: Path) -> None:
    summary = payload["summary"]
    if not isinstance(summary, dict):
        raise TypeError("summary must be a dictionary")

    lines = [
        "# Authentication Log Review",
        "",
        str(payload["scope_note"]),
        "",
        "## Summary",
        "",
        f"- Files reviewed: {summary['files_reviewed']}",
        f"- Events parsed: {summary['events_parsed']}",
        f"- Parse issues: {summary['parse_issues']}",
        f"- Anomalies found: {summary['anomalies_found']}",
        "",
        "## Findings",
        "",
    ]

    findings = payload["findings"]
    if isinstance(findings, list) and findings:
        for finding in findings:
            if isinstance(finding, dict):
                lines.append(f"- `{finding['rule']}` for `{finding['subject']}`: count {finding['count']} / threshold {finding['threshold']}")
    else:
        lines.append("- No threshold-based anomalies were found.")

    lines.extend(
        [
            "",
            "## Handoff",
            "",
            "- Treat this as a triage aid.",
            "- Confirm business context before escalation.",
            "- Share raw logs only with approved reviewers.",
        ]
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8")


summary = ReportSummary(files_reviewed=1, events_parsed=12, parse_issues=1, anomalies_found=1)
payload = build_report_payload(
    summary,
    [Anomaly("user_failure_threshold", "ana", 5, 3, "repeated failures for one account; review context")],
)
output_root = Path(".verification-temp/cyber-month03-reports")
write_json_report(payload, output_root / "summary.json")
write_markdown_report(payload, output_root / "summary.md")
print((output_root / "summary.md").read_text(encoding="utf-8").splitlines()[0])
