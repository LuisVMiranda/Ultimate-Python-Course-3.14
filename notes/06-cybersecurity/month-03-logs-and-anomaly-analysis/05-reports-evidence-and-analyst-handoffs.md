# 05 - Reports, Evidence, and Analyst Handoffs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Turn parsed events and anomalies into a reviewable report.
- Separate summary counts from sensitive raw evidence.
- Write neutral analyst handoff notes.
- Produce JSON output for machines and Markdown output for people.
- Avoid exposing unnecessary personal data in reports.

## 🧠 Layman Explanation

A good security report is like a clean shift handoff. It tells the next person what was checked, what stood out, what is missing, and what needs a human decision. It does not bury them in raw notes or make dramatic claims.

> Mental model: a report should help the next reviewer act, not force them to re-read every raw log line.

## 🌍 Why This Matters

Security work often fails at the handoff stage. A script may find useful patterns, but if the output is vague, noisy, or privacy-heavy, the analyst cannot use it confidently.

Professional reports usually need two shapes:

- Structured JSON so another tool can process the findings.
- Human-readable Markdown so a teammate can scan the situation quickly.

## 📚 Concept Walkthrough

| Report Part | Purpose | Privacy Habit |
|---|---|---|
| Scope | What files and time window were reviewed | Avoid full private paths when not needed |
| Summary | Counts of events, issues, and findings | Keep aggregate numbers first |
| Findings | Review signals with thresholds | Use neutral labels |
| Parser issues | Data quality warnings | Store short previews only |
| Next steps | Suggested review actions | Avoid unsupported accusations |

A report should also say what it did not inspect. Honest limits build trust.

## 💻 Code Example

```python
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
```

The JSON file supports automation. The Markdown file supports human review. Both keep the same careful scope note.

## ⚠️ Common Mistakes

- Dumping full raw log lines into a report by default.
- Omitting parse failures and making the data look cleaner than it is.
- Writing findings without thresholds.
- Hiding the scope or pretending the tool reviewed a whole environment.
- Recommending punishment or escalation before context review.

## 💡 Reminder

The best beginner report says what was checked, what was found, what was not checked, and what a human should review next.

## 🧼 Clean-Code Lens

- Build one payload, then render it to different formats.
- Use dataclasses for report inputs.
- Write output through a single report function per format.
- Keep handoff language neutral and repeatable.
- Include parser issue counts even when the report focuses on anomalies.

## 🧪 Practice Tasks

1. Add a `time_window` field to `ReportSummary`.
2. Add a `data_handling_note` to the JSON payload.
3. Change the Markdown output so findings are grouped by rule.
4. Write a report sentence that explains a limitation without sounding defensive.

## ✅ Knowledge Check

1. Why should a report include parse issue counts?
2. Why are JSON and Markdown both useful?
3. What is risky about copying raw log lines into shared reports?
4. Why should report language avoid making final accusations?
5. What should a scope note tell the reviewer?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: data quality, missing evidence, honest limitations
END

CHECK 2
BEGIN
  CONSIDER: machine processing, human scanning, same payload
END

CHECK 3
BEGIN
  CONSIDER: privacy, secrets, usernames, IP addresses
END

CHECK 4
BEGIN
  CONSIDER: context review, false positives, professional tone
END

CHECK 5
BEGIN
  CONSIDER: files, local fixtures, time window, exclusions
END
```

## 🔗 Resources

- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 🧭 Takeaways

- Reports should make evidence easier to review, not more sensitive.
- JSON and Markdown can be generated from the same structured payload.
- Neutral handoff language is part of defensive professionalism.
