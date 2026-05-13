# Repeatable Report Pipeline Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a repeatable report pipeline from CSV input to Markdown output.
- Validate schema, paths, row counts, and report privacy.
- Generate JSON metadata with an input fingerprint.
- Test the pipeline with `unittest`.
- Explain how the same workflow can support notebooks, scripts, and portfolio evidence.

## 🧠 Layman Explanation

This capstone is the full assembly line. Raw data enters at one controlled door. The pipeline checks it, calculates aggregate metrics, writes a report, writes a receipt, and proves with tests that the process still works.

You are not just producing a number. You are producing a repeatable way to produce the number.

> Key mental model: a pipeline is a report recipe that can be rerun under pressure.

## 🌍 Why This Matters

Employers value analysts who can refresh reports without drama. A repeatable pipeline shows practical engineering maturity: clear inputs, safe outputs, modular functions, metadata, warnings, tests, and careful wording. This is a strong portfolio project because it proves more than chart-making. It proves disciplined data work.

The dataset is synthetic support activity. Public output stays aggregate and avoids user-level details.

## 📚 Concept Walkthrough

| Pipeline Stage | Responsibility | Quality Check |
|---|---|---|
| Configuration | Define input and output locations | Paths stay inside project folder |
| Loading | Read CSV data | Required columns exist |
| Validation | Check values and counts | Negative or impossible numbers fail |
| Analysis | Group into metrics | Aggregates avoid raw records |
| Reporting | Write Markdown | No private identifiers |
| Metadata | Write JSON evidence | Hash, row count, warnings recorded |
| Tests | Protect behavior | Success and failure paths covered |

This capstone uses pandas for analysis and the Python standard library for paths, hashing, JSON, dataclasses, and tests.

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import json
import unittest
from dataclasses import dataclass
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {"ticket_id", "team", "priority", "status", "reply_hours"}


@dataclass(frozen=True)
class PipelineConfig:
    project_dir: Path
    input_csv: Path
    output_dir: Path
    report_name: str


def require_inside(base_dir: Path, candidate: Path) -> Path:
    base = base_dir.resolve()
    resolved = candidate.resolve()
    if not resolved.is_relative_to(base):
        raise ValueError("Configured paths must stay inside the project directory.")
    return resolved


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_support_data(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(sorted(missing))}")

    clean = frame.copy()
    clean["reply_hours"] = pd.to_numeric(clean["reply_hours"], errors="raise")
    if (clean["reply_hours"] < 0).any():
        raise ValueError("reply_hours cannot be negative.")
    if clean["team"].astype(str).str.strip().eq("").any():
        raise ValueError("team cannot be blank.")
    return clean


def summarize_support(frame: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    clean = frame.copy()
    clean["is_urgent_open"] = (
        clean["priority"].eq("Urgent") & clean["status"].eq("open")
    )
    summary = clean.groupby("team", as_index=False).agg(
        ticket_count=("ticket_id", "count"),
        urgent_open_count=("is_urgent_open", "sum"),
        average_reply_hours=("reply_hours", "mean"),
    )
    warnings: list[str] = []
    small_segments = summary.loc[summary["ticket_count"] < 2, "team"].tolist()
    if small_segments:
        warnings.append(
            "Small segment(s) need caution: " + ", ".join(map(str, small_segments))
        )
    return summary.sort_values("team").reset_index(drop=True), warnings


def write_report(summary: pd.DataFrame, warnings: list[str], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Support Pipeline Report", "", "## Team Metrics", ""]
    for row in summary.itertuples(index=False):
        lines.append(
            f"- {row.team}: {int(row.ticket_count)} ticket(s), "
            f"{int(row.urgent_open_count)} urgent open ticket(s), "
            f"{float(row.average_reply_hours):.2f} average reply hour(s)."
        )
    if warnings:
        lines.extend(["", "## Warnings", ""])
        lines.extend(f"- {warning}" for warning in warnings)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_metadata(
    input_path: Path,
    output_path: Path,
    row_count: int,
    warnings: list[str],
) -> Path:
    metadata = {
        "input_name": input_path.name,
        "input_sha256": file_sha256(input_path),
        "output_name": output_path.name,
        "row_count": row_count,
        "warnings": warnings,
    }
    metadata_path = output_path.with_suffix(".metadata.json")
    metadata_path.write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return metadata_path


def run_pipeline(config: PipelineConfig) -> tuple[Path, Path]:
    input_path = require_inside(config.project_dir, config.input_csv)
    output_dir = require_inside(config.project_dir, config.output_dir)
    report_path = require_inside(output_dir, output_dir / config.report_name)
    if report_path.suffix != ".md":
        raise ValueError("Report name must end with .md.")

    data = load_support_data(input_path)
    summary, warnings = summarize_support(data)
    write_report(summary, warnings, report_path)
    metadata_path = write_metadata(input_path, report_path, len(data), warnings)
    return report_path, metadata_path


class RepeatablePipelineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.project_dir = Path(".verification-temp") / "month08_pipeline"
        self.input_dir = self.project_dir / "inputs"
        self.output_dir = self.project_dir / "reports"
        self.input_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.input_csv = self.input_dir / "support.csv"
        self.input_csv.write_text(
            "\n".join(
                [
                    "ticket_id,team,priority,status,reply_hours",
                    "1,Billing,Urgent,open,2.5",
                    "2,Billing,Normal,closed,4.0",
                    "3,Product,Urgent,open,8.0",
                ]
            )
            + "\n",
            encoding="utf-8",
        )

    def test_pipeline_writes_report_and_metadata(self) -> None:
        report_path, metadata_path = run_pipeline(
            PipelineConfig(
                project_dir=self.project_dir,
                input_csv=self.input_csv,
                output_dir=self.output_dir,
                report_name="support-report.md",
            )
        )

        report = report_path.read_text(encoding="utf-8")
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        self.assertIn("Billing", report)
        self.assertIn("Small segment", report)
        self.assertEqual(metadata["row_count"], 3)
        self.assertEqual(metadata["input_name"], "support.csv")

    def test_missing_columns_are_rejected(self) -> None:
        self.input_csv.write_text("ticket_id,team\n1,Billing\n", encoding="utf-8")

        with self.assertRaises(ValueError):
            run_pipeline(
                PipelineConfig(
                    project_dir=self.project_dir,
                    input_csv=self.input_csv,
                    output_dir=self.output_dir,
                    report_name="support-report.md",
                )
            )

    def test_output_path_must_stay_inside_project(self) -> None:
        outside = self.project_dir.parent / "outside"

        with self.assertRaises(ValueError):
            run_pipeline(
                PipelineConfig(
                    project_dir=self.project_dir,
                    input_csv=self.input_csv,
                    output_dir=outside,
                    report_name="support-report.md",
                )
            )

    def test_report_avoids_raw_private_tokens(self) -> None:
        report_path, _metadata_path = run_pipeline(
            PipelineConfig(
                project_dir=self.project_dir,
                input_csv=self.input_csv,
                output_dir=self.output_dir,
                report_name="support-report.md",
            )
        )
        report = report_path.read_text(encoding="utf-8").lower()
        self.assertNotIn("@", report)
        self.assertNotIn("ticket_id", report)


if __name__ == "__main__":
    unittest.main()
```

The capstone keeps generated files inside `.verification-temp/month08_pipeline` during tests. In a real portfolio project, use a project folder such as `data/`, `reports/`, and `metadata/`, then document which files are safe to publish.

## 🧾 Capstone Review Checklist

| Review Question | Why It Matters |
|---|---|
| Can the pipeline run from a fresh checkout? | Finds hidden local assumptions |
| Are all paths constrained? | Reduces accidental private reads/writes |
| Are required columns checked? | Catches wrong exports early |
| Are warnings visible in report and metadata? | Prevents false confidence |
| Does the report avoid raw identifiers? | Protects privacy |
| Do tests cover failure paths? | Makes maintenance safer |

## ⚠️ Common Mistakes

- Treating the notebook as the only runnable source.
- Writing reports outside the project folder.
- Forgetting metadata until after the report is shared.
- Testing only the happy path.
- Publishing row-level records because they were useful during debugging.

## 💡 Reminder

A portfolio-ready pipeline should make reruns boring: clear command, clear files, clear checks, clear evidence.

## 🧼 Clean-Code Lens

- Keep the pipeline functions small and single-purpose.
- Make configuration explicit through a dataclass.
- Validate before writing.
- Keep public report wording aggregate.
- Test both successful reports and rejected inputs.

## 🧪 Practice Tasks

1. Add a command-line wrapper around `run_pipeline()`.
2. Add a CSV copy of the aggregate summary.
3. Add `created_at_utc` and Python version to metadata.
4. Add a warning when average reply hours exceed a threshold.
5. Add a test that proves changing the input changes the hash.

## ✅ Knowledge Check

1. What makes this capstone a pipeline instead of a one-off script?
2. Why does the pipeline write both Markdown and JSON?
3. Why should output paths stay inside the project directory?
4. Why are missing columns rejected instead of filled silently?
5. Why should tests include failure paths?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: repeatable stages, human report plus machine receipt, path boundary, schema contract, regression safety
  WATCH: raw identifiers, hidden state, untested bad inputs
END

PRACTICE
BEGIN
  ADD: CLI, CSV summary, timestamp/version, threshold warning, hash-change test
  KEEP: aggregate output and metadata evidence
END
```

## 🔗 Resources

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [pandas IO tools documentation](https://pandas.pydata.org/pandas-docs/stable/user_guide/io.html)

## 🧭 Takeaways

- A repeatable report pipeline turns data work into a reviewable process.
- Metadata and tests make reports easier to trust and maintain.
- Professional analysis protects private rows while still sharing useful aggregate evidence.
