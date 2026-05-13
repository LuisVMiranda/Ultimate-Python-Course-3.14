# 06 - CSV Cleanup Reporter Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a complete CSV cleanup reporter.
- Validate headers and row values.
- Write cleaned CSV, JSON manifest, and Markdown report artifacts.
- Keep raw inputs unchanged.
- Test the cleanup workflow end to end.

## 🧠 Layman Explanation

This capstone is a careful assistant for messy CSV files. It reads a customer export, keeps the original file untouched, writes a cleaned copy, and creates a report explaining what happened.

The goal is not to magically fix every row. The goal is to clean safe values, reject unsafe rows, and leave useful evidence.

> Key mental model: a cleanup tool should produce data, evidence, and a review path.

## 🌍 Why This Matters

This project mirrors real entry-level automation work: cleaning a spreadsheet export before import, preparing an operations report, checking a partner file, or creating repeatable evidence for a team. The employable version is not just a script that works once. It is a small system with clear boundaries and tests.

## 📚 Concept Walkthrough

| Component | Responsibility |
|---|---|
| `CleanupConfig` | Holds input and output paths |
| `CleanCustomer` | Represents one cleaned row |
| `parse_row()` | Validates and normalizes one CSV row |
| `read_customers()` | Reads accepted rows and rejected row messages |
| `write_clean_csv()` | Writes predictable cleaned output |
| `write_manifest()` | Writes machine-readable run evidence |
| `render_report()` | Writes human-readable review guidance |
| Tests | Prove safety and expected behavior |

The capstone deliberately does not delete, overwrite, or modify the raw source file.

## 💻 Code Example

```python
from __future__ import annotations

import csv
import json
import shutil
import unittest
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path


REQUIRED_HEADERS = {"customer_id", "name", "email", "status", "total_spend"}
CLEAN_HEADERS = ["customer_id", "name", "email", "status", "total_spend"]
STATUS_VALUES = {"active", "inactive", "pending"}


@dataclass(frozen=True)
class CleanupConfig:
    source_csv: Path
    output_folder: Path


@dataclass(frozen=True)
class CleanCustomer:
    customer_id: str
    name: str
    email: str
    status: str
    total_spend: str


@dataclass(frozen=True)
class CleanupResult:
    accepted_rows: int
    rejected_rows: int
    cleaned_csv: Path
    manifest_json: Path
    markdown_report: Path
    warnings: list[str]


def compact_spaces(text: str) -> str:
    return " ".join(text.strip().split())


def validate_headers(fieldnames: list[str] | None) -> None:
    headers = set(fieldnames or [])
    missing = sorted(REQUIRED_HEADERS - headers)
    if missing:
        raise ValueError(f"Missing required headers: {', '.join(missing)}")


def normalize_money(raw_total: str, row_number: int) -> str:
    cleaned = raw_total.strip().replace(",", "")
    try:
        value = float(cleaned)
    except ValueError as error:
        raise ValueError(f"Row {row_number}: total_spend must be numeric.") from error
    if value < 0:
        raise ValueError(f"Row {row_number}: total_spend cannot be negative.")
    return f"{value:.2f}"


def parse_row(row: dict[str, str], row_number: int) -> CleanCustomer:
    customer_id = compact_spaces(row["customer_id"])
    name = compact_spaces(row["name"]).title()
    email = compact_spaces(row["email"]).casefold()
    status = compact_spaces(row["status"]).casefold()
    total_spend = normalize_money(row["total_spend"], row_number)

    if not customer_id:
        raise ValueError(f"Row {row_number}: customer_id is required.")
    if not name:
        raise ValueError(f"Row {row_number}: name is required.")
    if "@" not in email:
        raise ValueError(f"Row {row_number}: email must contain @.")
    if status not in STATUS_VALUES:
        raise ValueError(f"Row {row_number}: unsupported status {status!r}.")

    return CleanCustomer(customer_id, name, email, status, total_spend)


def read_customers(source_csv: Path) -> tuple[list[CleanCustomer], list[str]]:
    with source_csv.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        validate_headers(reader.fieldnames)
        customers: list[CleanCustomer] = []
        errors: list[str] = []
        for row_number, row in enumerate(reader, start=2):
            try:
                customers.append(parse_row(row, row_number))
            except ValueError as error:
                errors.append(str(error))
    return customers, errors


def write_clean_csv(path: Path, customers: list[CleanCustomer]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=CLEAN_HEADERS)
        writer.writeheader()
        for customer in customers:
            writer.writerow(asdict(customer))


def build_manifest(source_csv: Path, customers: list[CleanCustomer], errors: list[str]) -> dict[str, object]:
    warnings = [f"{len(errors)} rows rejected for manual review."] if errors else []
    return {
        "schema_version": "csv-cleanup-report-v1",
        "source_name": source_csv.name,
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "accepted_rows": len(customers),
        "rejected_rows": len(errors),
        "warnings": warnings,
        "rejection_reasons": errors,
    }


def render_report(source_csv: Path, manifest: dict[str, object], cleaned_csv: Path) -> str:
    warnings = manifest["warnings"]
    warning_lines = "\n".join(f"- {warning}" for warning in warnings) if warnings else "- No warnings."
    return "\n".join(
        [
            f"# CSV Cleanup Report: {source_csv.name}",
            "",
            "## Summary",
            "",
            f"- Accepted rows: {manifest['accepted_rows']}",
            f"- Rejected rows: {manifest['rejected_rows']}",
            "",
            "## Outputs",
            "",
            f"- Cleaned CSV: `{cleaned_csv.name}`",
            "- JSON manifest: `cleanup-manifest.json`",
            "",
            "## Warnings",
            "",
            warning_lines,
            "",
            "## Review Checklist",
            "",
            "- Keep the raw input file unchanged.",
            "- Review rejected-row reasons before importing the cleaned CSV.",
            "- Confirm the cleaned CSV has the expected row count.",
            "- Share only aggregate report details when privacy matters.",
        ]
    )


def run_cleanup(config: CleanupConfig) -> CleanupResult:
    if not config.source_csv.exists() or not config.source_csv.is_file():
        raise FileNotFoundError(f"Source CSV not found: {config.source_csv}")
    if config.output_folder.resolve() == config.source_csv.parent.resolve():
        raise ValueError("Output folder must be separate from the raw input folder.")

    customers, errors = read_customers(config.source_csv)
    cleaned_csv = config.output_folder / "customers-clean.csv"
    manifest_json = config.output_folder / "cleanup-manifest.json"
    markdown_report = config.output_folder / "cleanup-report.md"

    write_clean_csv(cleaned_csv, customers)
    manifest = build_manifest(config.source_csv, customers, errors)
    manifest_json.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    markdown_report.write_text(render_report(config.source_csv, manifest, cleaned_csv), encoding="utf-8")

    return CleanupResult(
        accepted_rows=len(customers),
        rejected_rows=len(errors),
        cleaned_csv=cleaned_csv,
        manifest_json=manifest_json,
        markdown_report=markdown_report,
        warnings=list(manifest["warnings"]),
    )


class CsvCleanupReporterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "automation-m02-l06"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.raw_folder = self.workspace / "raw"
        self.output_folder = self.workspace / "out"
        self.raw_folder.mkdir(parents=True)
        self.source = self.raw_folder / "customers.csv"
        self.source.write_text(
            "customer_id,name,email,status,total_spend\n"
            "C001, ana   silva ,ANA@example.com, Active ,120.5\n"
            "C002,Bad Email,missing-email,active,99\n"
            "C003,Ben Lee,ben@example.com,pending,-5\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_cleanup_writes_outputs_and_preserves_raw_file(self) -> None:
        result = run_cleanup(CleanupConfig(self.source, self.output_folder))
        self.assertEqual(1, result.accepted_rows)
        self.assertEqual(2, result.rejected_rows)
        self.assertTrue(self.source.exists())
        self.assertTrue(result.cleaned_csv.exists())
        self.assertTrue(result.manifest_json.exists())
        self.assertTrue(result.markdown_report.exists())

    def test_cleaned_csv_contains_normalized_valid_row_only(self) -> None:
        result = run_cleanup(CleanupConfig(self.source, self.output_folder))
        cleaned_text = result.cleaned_csv.read_text(encoding="utf-8")
        self.assertIn("C001,Ana Silva,ana@example.com,active,120.50", cleaned_text)
        self.assertNotIn("missing-email", cleaned_text)

    def test_manifest_contains_counts_and_reasons(self) -> None:
        result = run_cleanup(CleanupConfig(self.source, self.output_folder))
        manifest = json.loads(result.manifest_json.read_text(encoding="utf-8"))
        self.assertEqual(1, manifest["accepted_rows"])
        self.assertEqual(2, manifest["rejected_rows"])
        self.assertEqual(2, len(manifest["rejection_reasons"]))

    def test_output_folder_cannot_be_raw_folder(self) -> None:
        with self.assertRaisesRegex(ValueError, "separate"):
            run_cleanup(CleanupConfig(self.source, self.raw_folder))


if __name__ == "__main__":
    unittest.main()
```

The capstone is intentionally plain. Plain automation is easier to review, easier to test, and easier to trust.

## ⚠️ Common Mistakes

- Editing the raw CSV instead of writing a separate cleaned output.
- Treating invalid emails or negative totals as harmless.
- Writing rejected full rows into a public report.
- Combining parsing, cleaning, output writing, and reporting in one large function.
- Forgetting tests for missing files and unsafe output folders.
- Claiming the report proves business truth when it only proves script behavior.

## 💡 Reminder

The best automation tools leave evidence: clean data, machine-readable metadata, human-readable review notes, and tests.

## 🧼 Clean-Code Lens

- Keep the workflow function small by delegating parsing, output writing, and reporting.
- Use data classes at boundaries where structure matters.
- Keep output files in a separate folder.
- Store rejection reasons without publishing raw private row values.
- Test both success paths and safety failures.

## 🧪 Practice Tasks

1. Add a `--dry-run` preview mode before writing files.
2. Add a `source_hash` field to the manifest.
3. Add a rejected-row CSV with row numbers and reasons only.
4. Add duplicate `customer_id` detection.
5. Add a short project README explaining inputs, outputs, and safety limits.

## ✅ Knowledge Check

1. Why does the capstone keep the raw CSV unchanged?
2. Which function validates the row shape before writing output?
3. Why does the output folder need to be separate from the raw folder?
4. What evidence does the JSON manifest provide?
5. Why are tests part of the capstone rather than optional polish?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: evidence preservation, parse_row, overwrite and confusion risk, counts and reasons, reliability proof
END

PRACTICE
BEGIN
  EXTEND: dry run, source hash, rejected reason file, duplicate ID check, README
  VERIFY: raw file unchanged, outputs stable, invalid rows excluded
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)

## 🧭 Takeaways

- A cleanup reporter should preserve raw input.
- Cleaned CSV, JSON manifest, and Markdown report serve different audiences.
- Row validation protects downstream tools.
- Reports should explain warnings without leaking private details.
- Tests make automation safe enough to reuse.

