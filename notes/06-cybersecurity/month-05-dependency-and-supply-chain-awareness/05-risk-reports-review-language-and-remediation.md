# 05 - Risk Reports, Review Language, and Remediation

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Convert dependency signals into neutral review findings.
- Separate evidence, impact, and next steps in a report.
- Prioritize findings without claiming certainty you do not have.
- Redact sensitive package source details.
- Write JSON and Markdown outputs for different audiences.

## 🧠 Layman Explanation

A dependency report is like an inspection note for a building. A good note does not say "the building is doomed" because one door needs checking. It says which door, what was observed, why it matters, and who should confirm the next step.

Good security writing is calm, specific, and useful.

> Mental model: a finding should help someone act without forcing them to guess or panic.

## 🌍 Why This Matters

Supply-chain findings often involve uncertainty. A direct URL might be approved. A broad version range might be intentional. A similar package name might be a false positive. The report should preserve that uncertainty while still making review work visible.

Teams need both machine-readable and human-readable output. JSON supports repeatable automation, while Markdown supports handoff, pull request comments, and analyst review.

## 📚 Concept Walkthrough

| Report Part | Purpose | Good Example |
|---|---|---|
| Label | Stable category for automation | `unpinned_dependency_review` |
| Evidence | What the tool observed | `requests has no visible version specifier` |
| Impact | Why review matters | `Install can resolve differently over time` |
| Next step | Human action | `Confirm lockfile or add a documented pin` |
| Scope note | Boundary statement | `Approved local files only; no registry queries` |

The report should avoid raw secrets, internal index tokens, private repository URLs, and unnecessary full file dumps.

## 💻 Code Example

```python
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
```

The report is useful because it keeps label, evidence, impact, and next step separate.

## ⚠️ Common Mistakes

- Writing "malicious package" when the evidence only says "similar name."
- Including full private URLs or tokens in reports.
- Reporting findings without next steps.
- Mixing parser errors with security labels without explaining the difference.
- Making severity depend on fear instead of impact and confidence.

## 💡 Reminder

A report that protects privacy and supports action is more valuable than a loud report that creates confusion.

## 🧼 Clean-Code Lens

- Sort findings deterministically.
- Keep redaction in a dedicated function.
- Write JSON for tools and Markdown for people.
- Use stable labels so tests and dashboards can rely on them.
- Keep scope notes visible in every report.

## 🧪 Practice Tasks

1. Add a `confidence` field with values such as `low`, `medium`, and `high`.
2. Add a Markdown section for parser issues.
3. Add redaction for `Authorization=` in source strings.
4. Write one high-quality next step for a similar-name finding.
5. Explain why reports should avoid unnecessary raw file dumps.

## ✅ Knowledge Check

1. Why should evidence and impact be separate fields?
2. Why is a scope note important in a dependency report?
3. Why should a report include next steps?
4. What kinds of source details should be redacted?
5. Why are stable labels useful for future automation?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: observed fact, reason it matters, review clarity
END

CHECK 2
BEGIN
  CONSIDER: local files, no registry query, no proof of compromise
END

CHECK 3
BEGIN
  CONSIDER: action, owner review, remediation path
END

CHECK 4
BEGIN
  CONSIDER: tokens, private URLs, internal package names, credentials
END

CHECK 5
BEGIN
  CONSIDER: tests, trend tracking, dashboards, repeatability
END
```

## 🔗 Resources

- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [OWASP CI/CD Security Risks: Insufficient Logging and Visibility](https://owasp.org/www-project-top-10-ci-cd-security-risks/CICD-SEC-10-Insufficient-Logging-And-Visibility)

## 🧭 Takeaways

- Dependency findings should be calm, specific, and actionable.
- Reports should protect private engineering details.
- JSON and Markdown serve different review workflows.
