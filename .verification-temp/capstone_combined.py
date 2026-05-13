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