# 05 - Structured Report Generation and Review

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Generate a short human-readable report from cleanup results.
- Separate human reports from machine-readable manifests.
- Use counts and warnings to guide review.
- Avoid leaking private row data in reports.
- Test that reports contain the right sections.

## 🧠 Layman Explanation

A report is the explanation you hand to a person. It should answer the practical questions: what file was processed, what changed, what failed, and what should be reviewed next.

A good report is not a wall of logs. It is a decision aid.

> Key mental model: a report should help a person decide what to trust and what to inspect.

## 🌍 Why This Matters

Automation often creates outputs for non-programmers: managers, analysts, operations staff, auditors, and teammates. They need enough context to act without reading the source code.

For data cleanup, the report should highlight accepted rows, rejected rows, output files, and warnings. It should not dump private customer records into a shareable Markdown file.

## 📚 Concept Walkthrough

| Report Section | Question It Answers |
|---|---|
| Summary | What happened? |
| Outputs | Which files were produced? |
| Warnings | What needs review? |
| Review checklist | What should a human check before using the output? |
| Limits | What did the script not do? |

## 💻 Code Example

```python
from __future__ import annotations

import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class CleanupReport:
    source_name: str
    cleaned_csv_name: str
    manifest_name: str
    accepted_rows: int
    rejected_rows: int
    warnings: list[str]


def render_markdown_report(report: CleanupReport) -> str:
    warning_lines = "\n".join(f"- {warning}" for warning in report.warnings) or "- No warnings."
    return "\n".join(
        [
            f"# Cleanup Report: {report.source_name}",
            "",
            "## Summary",
            "",
            f"- Accepted rows: {report.accepted_rows}",
            f"- Rejected rows: {report.rejected_rows}",
            "",
            "## Outputs",
            "",
            f"- Cleaned CSV: `{report.cleaned_csv_name}`",
            f"- JSON manifest: `{report.manifest_name}`",
            "",
            "## Warnings",
            "",
            warning_lines,
            "",
            "## Review Checklist",
            "",
            "- Confirm rejected-row count is expected.",
            "- Open the cleaned CSV before importing it elsewhere.",
            "- Keep the raw source file unchanged for evidence.",
            "- Do not publish private row-level data.",
        ]
    )


class MarkdownReportTests(unittest.TestCase):
    def test_report_contains_counts_outputs_and_review_checklist(self) -> None:
        report = CleanupReport(
            source_name="customers.csv",
            cleaned_csv_name="customers-clean.csv",
            manifest_name="customers-report.json",
            accepted_rows=8,
            rejected_rows=2,
            warnings=["2 rows need manual review."],
        )
        markdown = render_markdown_report(report)
        self.assertIn("Accepted rows: 8", markdown)
        self.assertIn("customers-clean.csv", markdown)
        self.assertIn("Review Checklist", markdown)


if __name__ == "__main__":
    unittest.main()
```

This report is intentionally short. The detailed machine-readable evidence belongs in JSON. The human report should point people to the decision and review steps.

## ⚠️ Common Mistakes

- Copying full rejected rows into a shareable report.
- Writing only console output and losing the evidence after the terminal closes.
- Mixing Markdown report text into the cleaned CSV.
- Omitting the limits of the cleanup process.
- Claiming the data is "fixed" when it was only normalized and validated.

## 💡 Reminder

Reports should be honest. "Rows rejected for review" is better than "everything cleaned" when the script skipped bad data.

## 🧼 Clean-Code Lens

- Create report data separately from report rendering.
- Keep report filenames predictable.
- Use counts, file names, and warnings instead of raw private fields.
- Include a review checklist.
- Test for required report sections.

## 🧪 Practice Tasks

1. Add a `Limits` section that says what the script does not verify.
2. Add an `Input` section that uses only the source file name.
3. Add warning severity labels such as `review` and `blocked`.
4. Write a test that confirms no email addresses appear in the Markdown report.

## ✅ Knowledge Check

1. How is a human-readable report different from a JSON manifest?
2. Why should reports avoid raw rejected rows?
3. What should a review checklist help the user do?
4. Why is "cleaned" sometimes too strong as a claim?
5. Why should report rendering be tested?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: human summary vs machine evidence, privacy, next action, honest limits, required sections
END

PRACTICE
BEGIN
  EXTEND: limits, source file name only, severity labels, no-email assertion
  WATCH: do not publish raw rows
END
```

## 🔗 Resources

- [Python 3.14 formatted string literals documentation](https://docs.python.org/3.14/reference/lexical_analysis.html#f-strings)
- [Python 3.14 `str.join` documentation](https://docs.python.org/3.14/library/stdtypes.html#str.join)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Human reports should guide review.
- JSON manifests should carry structured evidence.
- Privacy boundaries apply to generated reports.
- Honest warnings build trust.
- Report tests protect required communication.

