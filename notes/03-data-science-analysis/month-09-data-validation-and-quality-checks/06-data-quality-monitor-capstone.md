# Data Quality Monitor Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a repeatable data quality monitor for tabular data.
- Validate schema, types, missing values, duplicates, categories, ranges, and cross-field rules.
- Classify findings as errors or warnings.
- Write Markdown and JSON quality evidence.
- Test the monitor with `unittest` under Python 3.14.

## 🧠 Layman Explanation

This capstone is the checkpoint at the door of a recurring report. A support dataset arrives. The monitor checks whether the file matches the contract, whether values make sense, whether private fields are trying to sneak into public output, and whether the report should pass, warn, or fail.

The monitor does not replace human judgment. It gives human judgment better evidence.

> Key mental model: a monitor turns data quality from a guess into a repeatable decision.

## 🌍 Why This Matters

A portfolio project that only shows a final chart can look polished while hiding weak inputs. A portfolio project that includes validation, reporting, and tests proves stronger professional habits. Employers need analysts who can protect dashboards from silent input drift, explain quality risks, and build simple tools teammates can rerun.

The dataset is synthetic support-ticket data. The monitor reports rule names and counts, not raw customer details.

## 📚 Concept Walkthrough

| Monitor Stage | Responsibility | Quality Habit |
|---|---|---|
| Load | Read CSV input | Keep path and encoding explicit |
| Schema | Check required and unexpected columns | Stop when core shape is wrong |
| Type conversion | Parse dates and numbers | Detect conversion failures |
| Row checks | Validate IDs, categories, ranges, and dates | Catch impossible records |
| Thresholds | Warn about unusual aggregate patterns | Support review without overclaiming |
| Reporting | Write Markdown and JSON evidence | Share aggregate findings safely |
| Testing | Cover pass and fail scenarios | Prevent future regressions |

This project is intentionally lightweight. It uses pandas for tabular checks and the Python standard library for paths, JSON, dataclasses, and tests.

## 💻 Code Example

```python
from __future__ import annotations

import json
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "ticket_id",
    "team",
    "priority",
    "status",
    "opened_date",
    "closed_date",
    "reply_hours",
}
ALLOWED_COLUMNS = REQUIRED_COLUMNS | {"source_system"}
ALLOWED_PRIORITIES = {"Low", "Normal", "High", "Urgent"}
ALLOWED_STATUSES = {"open", "pending", "closed"}
PRIVATE_COLUMN_HINTS = ("email", "phone", "name", "comment")
CONTRACT_VERSION = "support-quality-v1"


@dataclass(frozen=True)
class Finding:
    level: str
    rule: str
    count: int
    message: str


def normalize_text(frame: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    clean = frame.copy()
    for column in columns:
        clean[column] = clean[column].astype("string").str.strip()
        clean.loc[clean[column].eq(""), column] = pd.NA
    return clean


def validate_schema(frame: pd.DataFrame) -> list[Finding]:
    findings: list[Finding] = []
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    unexpected = set(frame.columns).difference(ALLOWED_COLUMNS)

    for column in sorted(missing):
        findings.append(Finding("error", "required_column", 1, f"Missing required column: {column}."))

    private_unexpected = [
        column
        for column in sorted(unexpected)
        if any(hint in column.lower() for hint in PRIVATE_COLUMN_HINTS)
    ]
    for column in private_unexpected:
        findings.append(Finding("error", "private_column_exposure", 1, f"Unexpected private-looking column: {column}."))

    for column in sorted(unexpected.difference(private_unexpected)):
        findings.append(Finding("warning", "unexpected_column", 1, f"Unexpected column needs review: {column}."))

    return findings


def prepare_types(frame: pd.DataFrame) -> tuple[pd.DataFrame, list[Finding]]:
    findings = validate_schema(frame)
    if any(finding.level == "error" and finding.rule == "required_column" for finding in findings):
        return frame.copy(), findings

    clean = normalize_text(frame, ["ticket_id", "team", "priority", "status"])
    clean["opened_date"] = pd.to_datetime(clean["opened_date"], errors="coerce")
    clean["closed_date"] = pd.to_datetime(clean["closed_date"], errors="coerce")
    clean["reply_hours"] = pd.to_numeric(clean["reply_hours"], errors="coerce")

    if clean["opened_date"].isna().any():
        findings.append(Finding("error", "opened_date_parse", int(clean["opened_date"].isna().sum()), "Opened dates must parse."))
    if clean["reply_hours"].isna().any():
        findings.append(Finding("error", "reply_hours_numeric", int(clean["reply_hours"].isna().sum()), "Reply hours must be numeric."))

    return clean, findings


def validate_rows(frame: pd.DataFrame) -> list[Finding]:
    clean, findings = prepare_types(frame)
    if any(finding.level == "error" and finding.rule == "required_column" for finding in findings):
        return findings

    missing_id = clean["ticket_id"].isna()
    if missing_id.any():
        findings.append(Finding("error", "ticket_id_required", int(missing_id.sum()), "Ticket IDs cannot be blank."))

    duplicate_id = clean["ticket_id"].duplicated(keep=False) & clean["ticket_id"].notna()
    if duplicate_id.any():
        findings.append(Finding("error", "ticket_id_unique", int(duplicate_id.sum()), "Ticket IDs must be unique."))

    unknown_priority = ~clean["priority"].isin(ALLOWED_PRIORITIES)
    if unknown_priority.any():
        findings.append(Finding("error", "priority_allowed", int(unknown_priority.sum()), "Priority has unknown value(s)."))

    unknown_status = ~clean["status"].isin(ALLOWED_STATUSES)
    if unknown_status.any():
        findings.append(Finding("error", "status_allowed", int(unknown_status.sum()), "Status has unknown value(s)."))

    negative_reply = clean["reply_hours"] < 0
    if negative_reply.any():
        findings.append(Finding("error", "reply_hours_non_negative", int(negative_reply.sum()), "Reply hours cannot be negative."))

    closed_without_date = clean["status"].eq("closed") & clean["closed_date"].isna()
    if closed_without_date.any():
        findings.append(Finding("error", "closed_ticket_has_close_date", int(closed_without_date.sum()), "Closed tickets need a close date."))

    close_before_open = clean["closed_date"].notna() & (clean["closed_date"] < clean["opened_date"])
    if close_before_open.any():
        findings.append(Finding("error", "close_after_open", int(close_before_open.sum()), "Close date cannot be before open date."))

    urgent_share = float(clean["priority"].eq("Urgent").mean()) if len(clean) else 0.0
    if urgent_share > 0.40:
        findings.append(Finding("warning", "urgent_share_review", int(clean["priority"].eq("Urgent").sum()), "Urgent ticket share needs review."))

    small_teams = clean.groupby("team", dropna=False).size()
    small_team_count = int((small_teams < 2).sum())
    if small_team_count:
        findings.append(Finding("warning", "small_team_segments", small_team_count, "Some teams have fewer than two rows."))

    return findings


def decide_status(findings: list[Finding]) -> str:
    if any(finding.level == "error" for finding in findings):
        return "fail"
    if any(finding.level == "warning" for finding in findings):
        return "warn"
    return "pass"


def build_markdown(findings: list[Finding], row_count: int) -> str:
    status = decide_status(findings)
    lines = [
        "# Support Data Quality Report",
        "",
        f"- Contract version: {CONTRACT_VERSION}",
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
                f"{finding.count} affected item(s). {finding.message}"
            )
    lines.extend(
        [
            "",
            "## Publication Decision",
            "",
            "- Publish only when status is `pass`, or when warnings have documented approval.",
        ]
    )
    return "\n".join(lines) + "\n"


def run_monitor(input_csv: Path, output_dir: Path) -> tuple[Path, Path, str]:
    frame = pd.read_csv(input_csv)
    findings = validate_rows(frame)
    status = decide_status(findings)
    output_dir.mkdir(parents=True, exist_ok=True)

    report_path = output_dir / "support-quality-report.md"
    report_path.write_text(build_markdown(findings, len(frame)), encoding="utf-8")

    evidence_path = output_dir / "support-quality-report.json"
    payload = {
        "contract_version": CONTRACT_VERSION,
        "status": status,
        "row_count": len(frame),
        "findings": [asdict(finding) for finding in findings],
    }
    evidence_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report_path, evidence_path, status


class DataQualityMonitorTests(unittest.TestCase):
    def test_clean_data_passes(self) -> None:
        frame = pd.DataFrame(
            [
                {"ticket_id": "T-1", "team": "Billing", "priority": "Normal", "status": "closed", "opened_date": "2026-04-01", "closed_date": "2026-04-02", "reply_hours": "2.0"},
                {"ticket_id": "T-2", "team": "Billing", "priority": "High", "status": "open", "opened_date": "2026-04-03", "closed_date": "", "reply_hours": "1.5"},
                {"ticket_id": "T-3", "team": "Support", "priority": "Low", "status": "pending", "opened_date": "2026-04-04", "closed_date": "", "reply_hours": "4.0"},
                {"ticket_id": "T-4", "team": "Support", "priority": "Normal", "status": "closed", "opened_date": "2026-04-05", "closed_date": "2026-04-06", "reply_hours": "3.0"},
            ]
        )
        findings = validate_rows(frame)
        self.assertEqual([], findings)
        self.assertEqual("pass", decide_status(findings))

    def test_bad_data_fails_with_specific_rules(self) -> None:
        frame = pd.DataFrame(
            [
                {"ticket_id": "T-1", "team": "Billing", "priority": "urgent", "status": "closed", "opened_date": "2026-04-02", "closed_date": "", "reply_hours": "-1", "customer_email": "person@example.com"},
                {"ticket_id": "T-1", "team": "Billing", "priority": "Urgent", "status": "done", "opened_date": "bad-date", "closed_date": "2026-04-01", "reply_hours": "x", "customer_email": "other@example.com"},
            ]
        )
        findings = validate_rows(frame)
        rules = {finding.rule for finding in findings}
        self.assertIn("private_column_exposure", rules)
        self.assertIn("ticket_id_unique", rules)
        self.assertIn("priority_allowed", rules)
        self.assertIn("status_allowed", rules)
        self.assertIn("reply_hours_non_negative", rules)
        self.assertEqual("fail", decide_status(findings))


if __name__ == "__main__":
    unittest.main()
```

The test cases give the capstone professional weight. They prove the monitor can pass clean data and fail risky data for specific reasons.

## ⚠️ Common Mistakes

- Building a monitor that only checks one happy-path file.
- Reporting raw invalid rows in public output.
- Treating private-looking unexpected columns as harmless extras.
- Forgetting to test the failure path.
- Calling warnings "fine" without documented review.

## 💡 Reminder

A data quality monitor should make the publication decision visible: pass, warn, or fail.

## 🧼 Clean-Code Lens

- Keep rule definitions near named constants.
- Use dataclasses for consistent finding shape.
- Separate schema checks, type preparation, row validation, status decisions, and file writing.
- Test clean and broken datasets.
- Keep public reports aggregate and privacy-safe.

## 🧪 Practice Tasks

1. Add a `source_system` allowed-value rule.
2. Add a JSON field with counts by severity.
3. Add a warning when the row count drops below the previous run.
4. Add a command-line wrapper that accepts input and output paths.
5. Write a portfolio README paragraph explaining what the monitor proves.

## ✅ Knowledge Check

1. Why does the monitor check schema before row-level rules?
2. Why is `private_column_exposure` treated as an error?
3. What makes the final status `fail`, `warn`, or `pass`?
4. Why do the tests check for specific rule names?
5. What should a reviewer do before publishing a report with warnings?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: required shape, privacy risk, severity decision, regression tests, approval
  WATCH: warnings require documented review
END

PRACTICE
BEGIN
  ADD: source_system rule, severity counts, previous row-count comparison
  EXTEND: argparse wrapper, portfolio explanation
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [pandas user guide: Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)
- [pandas API reference: DataFrame.duplicated](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html)
- [pandas API reference: pandas.to_datetime](https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html)

## 🧭 Takeaways

- A strong data quality monitor checks shape, values, relationships, privacy, and thresholds.
- Structured findings make reports, JSON evidence, and tests consistent.
- Validation is portfolio-worthy because it proves trustworthy analytical engineering, not just chart production.
