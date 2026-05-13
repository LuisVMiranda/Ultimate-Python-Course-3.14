# Quality Reports And Monitoring Workflows

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a data quality report in plain language.
- Summarize validation checks as errors, warnings, and passing checks.
- Write Markdown and JSON quality evidence.
- Design a lightweight monitor workflow for recurring datasets.
- Keep monitor outputs useful without leaking private data.

## 🧠 Layman Explanation

A quality report is a receipt for the checks you ran. It does not just say "the data looked fine." It lists what was checked, what passed, what failed, and what still needs caution.

A monitor is the repeatable habit of creating that receipt every time new data arrives. It helps a team notice when a trusted dataset starts drifting.

> Key mental model: a data quality monitor is a smoke alarm for analysis inputs.

## 🌍 Why This Matters

Recurring reports are fragile when nobody checks the input. The dashboard may refresh every morning, but the export feeding it might be missing rows, adding columns, changing categories, or including private fields. A lightweight quality monitor gives analysts a practical safety net without requiring a large data platform.

A professional monitor should be boring in the best way: clear rules, stable output, small functions, predictable warnings, and evidence that a reviewer can scan quickly.

## 📚 Concept Walkthrough

| Output | Purpose | Public-Safe Content |
|---|---|---|
| Markdown report | Human review | Rule names, severity, counts, summary |
| JSON evidence | Automation and audit trail | Contract version, row count, statuses |
| Exit decision | Workflow control | `pass`, `warn`, or `fail` |
| Metadata | Reproducibility | Input name, check timestamp, software notes |
| Trend log | Drift review | Aggregate counts over time |

Quality reports should explain what to do next. A report that lists errors but does not say whether the pipeline should stop leaves too much judgment hidden.

## 💻 Code Example

```python
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    level: str
    rule: str
    count: int
    message: str


def decide_status(findings: list[Finding]) -> str:
    if any(finding.level == "error" for finding in findings):
        return "fail"
    if any(finding.level == "warning" for finding in findings):
        return "warn"
    return "pass"


def build_markdown_report(findings: list[Finding], row_count: int) -> str:
    status = decide_status(findings)
    lines = [
        "# Data Quality Report",
        "",
        f"- Status: {status}",
        f"- Row count: {row_count}",
        f"- Finding count: {len(findings)}",
        "",
        "## Findings",
        "",
    ]
    if not findings:
        lines.append("- No validation findings.")
    else:
        for finding in findings:
            lines.append(
                f"- {finding.level.upper()} `{finding.rule}`: "
                f"{finding.count} row(s). {finding.message}"
            )
    lines.extend(
        [
            "",
            "## Next Step",
            "",
            "- Failures should block publication until corrected or approved.",
        ]
    )
    return "\n".join(lines) + "\n"


def write_quality_outputs(
    findings: list[Finding],
    row_count: int,
    report_path: Path,
) -> Path:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(build_markdown_report(findings, row_count), encoding="utf-8")
    evidence_path = report_path.with_suffix(".json")
    payload = {
        "status": decide_status(findings),
        "row_count": row_count,
        "findings": [asdict(finding) for finding in findings],
    }
    evidence_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return evidence_path


demo_findings = [
    Finding("warning", "small_segment", 1, "One team has fewer than three rows."),
    Finding("error", "duplicate_ticket_id", 2, "Ticket IDs must be unique."),
]

markdown = build_markdown_report(demo_findings, row_count=12)
print(markdown.splitlines()[0])
print(decide_status(demo_findings))
```

The Markdown report is for humans. The JSON evidence is for automation, tests, or later comparison. Both show counts and messages without exposing raw rows.

## ⚠️ Common Mistakes

- Writing reports that say "failed" without explaining which rule failed.
- Including customer names, emails, comments, or ticket details in a public quality report.
- Treating warnings as invisible because they do not stop the pipeline.
- Changing report formats every week so trends cannot be compared.
- Creating a monitor that is too complex for beginners to run or test.

## 💡 Reminder

A useful quality report tells the reviewer what happened, how serious it is, and what should happen next.

## 🧼 Clean-Code Lens

- Use one structured finding shape across all checks.
- Derive the final status from findings instead of hand-writing it.
- Keep human reports and machine evidence consistent.
- Write files with explicit UTF-8 encoding.
- Keep outputs aggregate and privacy-aware by default.

## 🧪 Practice Tasks

1. Add a `contract_version` field to the JSON evidence.
2. Add separate counts for errors and warnings in the Markdown report.
3. Add a "Checks Passed" section for rules that found no issue.
4. Explain how a daily monitor differs from a one-time notebook check.
5. Draft a privacy rule for what is allowed in public quality reports.

## ✅ Knowledge Check

1. What is the purpose of a quality report?
2. Why might a monitor write both Markdown and JSON?
3. How should the final status be determined?
4. Why are stable report formats important for recurring workflows?
5. What kind of content should be excluded from public quality outputs?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: evidence, human review, automation, status derivation, privacy
  WATCH: warning visibility matters
END

PRACTICE
BEGIN
  ADD: contract version, severity counts, passed checks
  DESCRIBE: recurring monitor, public output privacy policy
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [pandas user guide: IO tools](https://pandas.pydata.org/docs/user_guide/io.html)

## 🧭 Takeaways

- Quality reports make validation visible and reviewable.
- Monitors turn validation into a repeatable workflow.
- Public quality evidence should explain defects without exposing private records.
