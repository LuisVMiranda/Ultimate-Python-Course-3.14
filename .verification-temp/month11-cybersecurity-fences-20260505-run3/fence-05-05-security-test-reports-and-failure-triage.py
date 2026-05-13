from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


SECRET_RE = re.compile(r"(?i)(password|token|api[_-]?key)\s*[:=]\s*([^\s,;]+)")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


@dataclass(frozen=True)
class SecurityFinding:
    finding_id: str
    category: str
    severity: str
    evidence: str
    next_step: str


def redact_report_text(text: str) -> str:
    text = SECRET_RE.sub(lambda match: f"{match.group(1)}=[REDACTED]", text)
    return EMAIL_RE.sub("[EMAIL]", text)


def safe_finding(finding: SecurityFinding) -> SecurityFinding:
    return SecurityFinding(
        finding_id=finding.finding_id,
        category=finding.category,
        severity=finding.severity,
        evidence=redact_report_text(finding.evidence),
        next_step=redact_report_text(finding.next_step),
    )


def write_security_reports(output_root: Path, findings: list[SecurityFinding]) -> tuple[Path, Path]:
    output_root.mkdir(parents=True, exist_ok=True)
    safe_findings = [safe_finding(finding) for finding in findings]
    json_path = output_root / "security-test-report.json"
    md_path = output_root / "security-test-report.md"
    json_path.write_text(
        json.dumps({"finding_count": len(safe_findings), "findings": [asdict(item) for item in safe_findings]}, indent=2),
        encoding="utf-8",
    )
    lines = ["# Security Test Report", ""]
    for finding in safe_findings:
        lines.extend(
            [
                f"## {finding.finding_id}: {finding.category}",
                "",
                f"- Severity: {finding.severity}",
                f"- Evidence: {finding.evidence}",
                f"- Next step: {finding.next_step}",
                "",
            ]
        )
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return json_path, md_path


if __name__ == "__main__":
    finding = SecurityFinding(
        "SEC-001",
        "redaction",
        "medium",
        "Report showed token=abc123456 and owner maya@example.test",
        "Confirm report writer redacts token before Markdown output.",
    )
    reports = write_security_reports(Path.cwd() / ".verification-temp" / "month11-reporting", [finding])
    print([str(path.name) for path in reports])