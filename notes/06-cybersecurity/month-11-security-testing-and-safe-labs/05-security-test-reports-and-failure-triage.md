# 05 - Security Test Reports and Failure Triage

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Summarize security test results without exposing sensitive details.
- Classify failures with neutral review language.
- Redact secrets and personal data from report text.
- Generate JSON and Markdown reports from local test findings.

## 🧠 Layman Explanation

A security test report is a repair note, not a public accusation. It should tell the team what failed, why it matters, and what to check next. It should not leak secrets, shame a person, or exaggerate beyond the evidence.

Good triage language is calm: "access-control regression observed in local fixture" is more useful than "the system is broken."

> Mental model: report the behavior, protect the data, and point to the next review step.

## 🌍 Why This Matters

Developers, analysts, managers, and auditors may all read security test output. Reports must be precise enough for engineering and safe enough for sharing. A raw traceback or copied request body can leak the same secrets the test was meant to protect.

Report quality is part of security quality.

## 📚 Concept Walkthrough

| Report Field | Purpose | Safety Habit |
|---|---|---|
| Finding ID | Stable reference | Avoid personal names |
| Category | Type of control | Use expected vocabulary |
| Severity | Review priority | Explain impact cautiously |
| Evidence | What the test observed | Redact before writing |
| Next step | Repair direction | Keep it actionable |

## 💻 Code Example

```python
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
```

The report writer stores structured JSON for automation and Markdown for human review. Both outputs pass through the same redaction function.

## ⚠️ Common Mistakes

- Pasting raw secrets into "evidence" fields.
- Treating one local test failure as proof of a production breach.
- Using blame-heavy language that slows repair.
- Writing only Markdown and losing structured data for automation.
- Writing only JSON and making human review harder.

## 💡 Reminder

A finding should be specific enough to fix and careful enough to share with the right audience.

## 🧼 Clean-Code Lens

- Use one redaction path for every report format.
- Keep finding data structured before rendering it.
- Sort or number findings predictably.
- Separate observed evidence from recommended next steps.
- Avoid storing unnecessary raw inputs in reports.

## 🧪 Practice Tasks

1. Add a `status` field such as `open`, `fixed`, or `needs-review`.
2. Add a severity allowlist and reject unknown values.
3. Write a test that proves raw emails are absent from both report files.
4. Add a short "scope" section to the Markdown report.
5. Rewrite an exaggerated finding into neutral review language.

## ✅ Knowledge Check

1. Why should evidence be redacted before report output?
2. What is the benefit of writing both JSON and Markdown?
3. Why should severity language be cautious?
4. Which function protects both report formats in the example?
5. What is the difference between evidence and next step?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: privacy, secrets, safe handoff, least exposure
END

QUESTION 2
BEGIN
  CONSIDER: automation, human review, audit trail
END

QUESTION 3
BEGIN
  CONSIDER: evidence limits, avoid exaggeration, prioritize repair
END

QUESTION 4
BEGIN
  CONSIDER: safe_finding, redact_report_text, shared path
END

QUESTION 5
BEGIN
  CONSIDER: observed behavior, remediation direction, separate facts
END
```

## 🔗 Resources

- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)
- [NIST SP 800-115: Technical Guide to Information Security Testing and Assessment](https://csrc.nist.gov/pubs/sp/800/115/final)

## 🧭 Takeaways

- Security reports should help repair, not create new leaks.
- Structured findings are easier to render safely.
- Redaction must happen before JSON and Markdown output.
- Neutral language keeps the focus on evidence and next action.

