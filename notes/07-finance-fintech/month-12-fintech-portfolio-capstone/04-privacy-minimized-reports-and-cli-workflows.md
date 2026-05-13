# Privacy-Minimized Reports and CLI Workflows

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a JSON report that summarizes finance findings without leaking private fields.
- Build a small command-line workflow around local files.
- Validate paths and required arguments before writing output.
- Explain why report minimization matters in portfolio projects.

## 🧠 Layman Explanation

A report should tell the reviewer what matters without copying everything it saw. If a transaction row contains an account label, private note, or customer-like value, the summary does not need to repeat it.

The CLI is the front desk of the toolkit. It accepts local file paths, asks for a clear output path, and calls the real logic.

> Key mental model: reports should be useful enough for review and small enough to avoid unnecessary exposure.

## 🌍 Why This Matters

Reports are often shared, attached, archived, or copied. A careless report can leak more information than the original bug required. A capstone project should prove that the learner can make useful outputs without dumping raw finance data.

| Report Element | Include? | Reason |
|---|---|---|
| Transaction count | Yes | Supports review without exposing rows |
| Finding statuses | Yes | Shows what needs attention |
| Total by category | Sometimes | Useful when categories are not identifying |
| Account label | No | Financial identifier |
| Private note | No | Sensitive free text |
| Full source path | No | May reveal local user or company structure |

## 📚 Concept Walkthrough

| CLI Step | Responsibility | Safety Habit |
|---|---|---|
| Parse arguments | Collect local input and output paths | Require explicit values |
| Validate paths | Check that input exists and output is not a directory | Fail before partial work |
| Build report | Summarize findings and totals | Use an allowlist |
| Write JSON | Store predictable output | Use UTF-8 and sorted keys |
| Return exit code | Tell the shell success or failure | Avoid hidden exceptions where possible |

This lesson keeps the CLI small. The final capstone can add subcommands after the core path works.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from decimal import Decimal
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    reference: str
    status: str


def summarize_findings(findings: list[Finding]) -> dict[str, object]:
    status_counts: dict[str, int] = {}
    for finding in findings:
        status_counts[finding.status] = status_counts.get(finding.status, 0) + 1
    return {
        "finding_count": len(findings),
        "status_counts": dict(sorted(status_counts.items())),
        "sample_references": [finding.reference for finding in findings[:3]],
    }


def build_minimized_report(
    transaction_count: int,
    net_total: Decimal,
    findings: list[Finding],
    source_name: str,
) -> dict[str, object]:
    return {
        "schema_version": 1,
        "source_name": Path(source_name).name,
        "transaction_count": transaction_count,
        "net_total": str(net_total),
        "reconciliation": summarize_findings(findings),
        "privacy_notice": "Report excludes account labels, private notes, and raw transaction rows.",
        "project_notice": "Educational portfolio evidence only; not financial, legal, tax, banking, or compliance advice.",
    }


def write_report(report: dict[str, object], output_path: Path) -> None:
    if output_path.exists() and output_path.is_dir():
        raise ValueError("Output path must be a file, not a directory")
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Write a minimized fictional finance report.")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-name", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    findings = [
        Finding("invoice-100", "amount_mismatch"),
        Finding("external-999", "missing_ledger"),
    ]
    report = build_minimized_report(
        transaction_count=4,
        net_total=Decimal("1297.65"),
        findings=findings,
        source_name=args.source_name,
    )
    write_report(report, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

The example uses hard-coded fictional findings so the reporting layer is easy to inspect. In the full capstone, these findings come from the reconciliation engine.

## ⚠️ Common Mistakes

- Including full raw rows "just in case."
- Writing absolute source paths that expose local folder names.
- Adding account labels to sample references.
- Treating JSON output as harmless because it is machine-readable.
- Catching every exception and hiding the real problem from the user.

## 💡 Reminder

Every report field should earn its place.

## 🧼 Clean-Code Lens

- Build reports through explicit dictionaries with stable keys.
- Use allowlists for exported fields.
- Keep CLI parsing separate from report-building logic.
- Write output with a predictable encoding.
- Include honest project notices so the report cannot be mistaken for regulated advice.

## 🧪 Practice Tasks

1. Add an `--overwrite` flag and refuse to replace files unless it is present.
2. Remove `sample_references` and compare how the report changes.
3. Add a test that checks `private_note` never appears in the report text.
4. Add a `generated_on` argument instead of using the live clock.
5. Explain which report fields would need review before sharing outside a team.

## ✅ Knowledge Check

1. Why does the report use `Path(source_name).name`?
2. What is the difference between useful summary data and raw sensitive data?
3. Why should a CLI validate the output path before writing?
4. Why is sorted JSON helpful for tests and reviews?
5. Why does the report include a project notice?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: basename, avoid full local path, privacy
END

QUESTION 2
BEGIN
  COMPARE: counts/statuses/totals, account labels/private notes/raw rows
END

QUESTION 3
BEGIN
  CONSIDER: fail early, avoid partial work, clearer errors
END

QUESTION 4
BEGIN
  CONSIDER: deterministic output, diff review, test snapshots
END

QUESTION 5
BEGIN
  CONSIDER: boundaries, no advice, no certification
END
```

## 🔗 Resources

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Reports should summarize enough for review without copying sensitive raw data.
- CLI workflows should validate explicit local paths before writing files.
- Privacy minimization is part of the portfolio story, not an afterthought.
