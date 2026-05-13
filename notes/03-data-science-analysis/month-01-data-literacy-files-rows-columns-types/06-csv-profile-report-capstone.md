# CSV Profile Report Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine CSV loading, validation, conversion, and summaries.
- Build a small CSV profile report with Python's standard library.
- Save report output as readable JSON.
- Include privacy and limitation notes.
- Add focused tests for report behavior.

## 🧠 Layman Explanation

A profile report is a first inspection of a dataset. It does not answer every business question. It tells you what is in the file, how complete it appears, which columns look numeric or categorical, and which issues need review before deeper analysis.

> Key mental model: a profile report is the dataset's health check, not the final diagnosis.

This capstone ties the month together by turning a CSV file into structured evidence.

## 🌍 Why This Matters

Data jobs often begin with a file someone else exported. Before building dashboards, notebooks, forecasts, or machine learning features, professionals create quick evidence: row count, columns, missing values, type assumptions, privacy flags, and limitations.

## 📚 Capstone Design

| Component | Responsibility | Why It Matters |
|---|---|---|
| Loader | Read CSV rows and headers | Keeps file access isolated |
| Profiler | Count rows, blanks, and simple types | Creates review evidence |
| Privacy check | Flag sensitive column names | Prevents careless sharing |
| Reporter | Save JSON output | Makes results repeatable |
| Tests | Check critical behavior | Prevents quiet regressions |

## 💻 Code Example

```python
import csv
import json
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import mean, median
from typing import Any


SENSITIVE_HEADER_PARTS = ("name", "email", "phone", "address", "token", "ssn")


def load_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    with path.open(newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        headers = [header.strip() for header in (reader.fieldnames or [])]

        if not headers or any(not header for header in headers):
            raise ValueError("CSV file must include non-blank headers")

        return headers, [row for row in reader]


def can_parse_decimal(value: str) -> bool:
    if not value.strip():
        return False
    try:
        Decimal(value)
    except InvalidOperation:
        return False
    return True


def profile_column(rows: list[dict[str, str]], column: str) -> dict[str, Any]:
    raw_values = [row.get(column, "").strip() for row in rows]
    present_values = [value for value in raw_values if value]
    numeric_values = [Decimal(value) for value in present_values if can_parse_decimal(value)]

    profile: dict[str, Any] = {
        "missing_count": len(raw_values) - len(present_values),
        "present_count": len(present_values),
        "detected_type": "numeric" if len(numeric_values) == len(present_values) and present_values else "text",
    }

    if profile["detected_type"] == "numeric":
        profile["minimum"] = str(min(numeric_values))
        profile["maximum"] = str(max(numeric_values))
        profile["mean"] = str(mean(numeric_values))
        profile["median"] = str(median(numeric_values))
    else:
        profile["top_values"] = dict(Counter(present_values).most_common(5))

    return profile


def find_sensitive_headers(headers: list[str]) -> list[str]:
    flagged = []
    for header in headers:
        normalized = header.lower().replace("-", "_")
        if any(part in normalized for part in SENSITIVE_HEADER_PARTS):
            flagged.append(header)
    return flagged


def build_profile_report(path: Path) -> dict[str, Any]:
    headers, rows = load_csv(path)
    columns = {header: profile_column(rows, header) for header in headers}

    return {
        "source_file": path.name,
        "row_count": len(rows),
        "column_count": len(headers),
        "columns": columns,
        "privacy_flags": find_sensitive_headers(headers),
        "limitations": [
            "This profile describes structure and simple summaries only.",
            "It does not prove cause, representativeness, or business performance.",
            "Privacy flags are based on column names and require human review.",
        ],
    }


def save_report(report: dict[str, Any], output_path: Path) -> None:
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
```

The code avoids printing raw rows. The report includes aggregate evidence and limitations instead.

## 🧪 Focused Test Example

```python
import unittest
from pathlib import Path


class ProfileReportTests(unittest.TestCase):
    def test_profile_report_counts_rows_and_flags_email(self) -> None:
        test_folder = Path(".profile-report-test")
        test_folder.mkdir(exist_ok=True)
        path = test_folder / "sales.csv"

        try:
            path.write_text(
                "sale_id,customer_email,region,amount\n"
                "S001,a@example.com,North,120.50\n"
                "S002,b@example.com,South,\n",
                encoding="utf-8",
            )

            report = build_profile_report(path)
        finally:
            if path.exists():
                path.unlink()
            if test_folder.exists():
                test_folder.rmdir()

        self.assertEqual(report["row_count"], 2)
        self.assertIn("customer_email", report["privacy_flags"])
        self.assertEqual(report["columns"]["amount"]["missing_count"], 1)


if __name__ == "__main__":
    unittest.main()
```

This test checks structure, privacy flagging, and missing-value behavior without exposing real personal data.

## ⚠️ Common Mistakes

- Calling a profile report a full analysis.
- Saving raw rows into the public report.
- Guessing numeric types from only the first row.
- Dropping missing values without reporting how many were dropped.
- Forgetting to test privacy flags and missing-value counts.

## 💡 Reminder

The goal is repeatable inspection. A future notebook, chart, or model should start from evidence like this.

## 🧼 Clean-Code Lens

- Keep loading, profiling, privacy checks, and saving in separate functions.
- Use aggregate counts instead of raw sensitive values.
- Store limitations inside the report.
- Write tests for the behaviors most likely to break trust.
- Keep the first version standard-library-first before adding larger tools.

## 🧪 Practice Tasks

1. Create a `sales.csv` file and run `build_profile_report`.
2. Add `product` and `quantity` columns, then inspect their detected types.
3. Modify `SENSITIVE_HEADER_PARTS` to flag `birth_date`.
4. Add a test for a CSV with blank headers.
5. Write a short report note explaining what the profile cannot prove.

## ✅ Knowledge Check

1. What is the purpose of a CSV profile report?
2. Why does the report include limitations?
3. Why should privacy flags use aggregate column names instead of raw values?
4. What behavior does the test example verify?
5. Why is standard-library-first useful in Month 01?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: Path, load_csv, build_profile_report, save_report
END

TASK 2
BEGIN
  CONSIDER: text product, numeric quantity, missing values
END

TASK 3
BEGIN
  CONSIDER: sensitive keyword list, header normalization
END

TASK 4
BEGIN
  CONSIDER: ValueError, non-blank headers, temporary CSV
END

TASK 5
BEGIN
  CONSIDER: no causation, no representativeness proof, human review needed
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)

## 🧭 Takeaways

- A profile report is a reliable first look at a dataset.
- CSV loading, conversion, privacy checks, and reporting should be separate.
- Limitations protect the reader from overclaiming.
- Tests make beginner analysis code more professional.
