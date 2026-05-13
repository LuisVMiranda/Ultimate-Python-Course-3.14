from __future__ import annotations

import argparse
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
from pathlib import Path
import re
import sys
import unittest


CENTS = Decimal("0.01")
MONEY_TEXT = re.compile(r"^[0-9]+(?:\.[0-9]{1,2})?$")
ALLOWED_KINDS = {"income", "expense"}
ALLOWED_CATEGORIES = {"income", "housing", "food", "transportation", "savings", "utilities", "other"}
ALLOWED_INPUT_FIELDS = {"label", "kind", "category", "amount"}


@dataclass(frozen=True)
class BudgetLine:
    label: str
    kind: str
    category: str
    amount: Decimal


def parse_money(text: str) -> Decimal:
    cleaned = text.strip()
    if not MONEY_TEXT.fullmatch(cleaned):
        raise ValueError("amount must be a non-negative decimal with at most two cents digits")
    try:
        return Decimal(cleaned).quantize(CENTS, rounding=ROUND_HALF_UP)
    except InvalidOperation as exc:
        raise ValueError("amount is not a valid decimal") from exc


def load_budget_lines(path: Path) -> list[BudgetLine]:
    raw_entries = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw_entries, list):
        raise ValueError("budget file must contain a list")
    lines: list[BudgetLine] = []
    for index, entry in enumerate(raw_entries, start=1):
        if not isinstance(entry, dict):
            raise ValueError(f"entry {index} must be an object")
        extra_fields = set(entry) - ALLOWED_INPUT_FIELDS
        if extra_fields:
            raise ValueError(f"entry {index} has unsupported private or unknown fields")
        try:
            lines.append(
                BudgetLine(
                    label=str(entry["label"]),
                    kind=str(entry["kind"]),
                    category=str(entry["category"]),
                    amount=parse_money(str(entry["amount"])),
                )
            )
        except KeyError as exc:
            raise ValueError(f"entry {index} is missing {exc.args[0]}") from exc
    return lines


def validate_line(line: BudgetLine) -> list[str]:
    issues: list[str] = []
    if not line.label.strip():
        issues.append("label is required")
    if line.kind not in ALLOWED_KINDS:
        issues.append("kind must be income or expense")
    if line.category not in ALLOWED_CATEGORIES:
        issues.append("category is not supported")
    if line.kind == "income" and line.category != "income":
        issues.append("income lines must use the income category")
    if line.amount < Decimal("0.00"):
        issues.append("amount cannot be negative")
    return issues


def summarize_budget(lines: list[BudgetLine]) -> dict[str, object]:
    validation_errors = {line.label: validate_line(line) for line in lines if validate_line(line)}
    if validation_errors:
        return {"status": "invalid", "errors": validation_errors}

    income = sum((line.amount for line in lines if line.kind == "income"), Decimal("0.00"))
    expenses = sum((line.amount for line in lines if line.kind == "expense"), Decimal("0.00"))
    categories: dict[str, Decimal] = {}
    for line in lines:
        if line.kind == "expense":
            categories[line.category] = categories.get(line.category, Decimal("0.00")) + line.amount

    return {
        "status": "ok",
        "income": income,
        "expenses": expenses,
        "remaining": income - expenses,
        "category_totals": categories,
    }


def decimal_report_value(value: object) -> object:
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, dict):
        return {str(key): decimal_report_value(item) for key, item in sorted(value.items())}
    return value


def build_json_report(summary: dict[str, object]) -> dict[str, object]:
    report = {key: decimal_report_value(value) for key, value in summary.items()}
    report["privacy_note"] = "Report uses fictional data and excludes names, account numbers, and raw notes."
    return report


def build_markdown_report(report: dict[str, object]) -> str:
    if report["status"] != "ok":
        return "# Budget Report\n\nStatus: invalid\n"
    categories = report.get("category_totals", {})
    lines = [
        "# Budget Report",
        "",
        f"Income: {report['income']}",
        f"Expenses: {report['expenses']}",
        f"Remaining: {report['remaining']}",
        "",
        "## Category Totals",
    ]
    for category, amount in categories.items():
        lines.append(f"- {category}: {amount}")
    lines.extend(["", f"Privacy note: {report['privacy_note']}"])
    return "\n".join(lines) + "\n"


def write_reports(input_path: Path, output_dir: Path) -> tuple[Path, Path]:
    lines = load_budget_lines(input_path)
    summary = summarize_budget(lines)
    report = build_json_report(summary)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "budget-report.json"
    markdown_path = output_dir / "budget-report.md"
    json_path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    markdown_path.write_text(build_markdown_report(report), encoding="utf-8")
    return json_path, markdown_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Create a privacy-aware budget report from fictional JSON data.")
    parser.add_argument("--input", required=True, help="Path to fictional budget JSON.")
    parser.add_argument("--output-dir", required=True, help="Directory for generated reports.")
    return parser


class BudgetCalculatorTests(unittest.TestCase):
    def test_summary_totals(self) -> None:
        lines = [
            BudgetLine("paycheck", "income", "income", Decimal("3200.00")),
            BudgetLine("rent", "expense", "housing", Decimal("1200.00")),
            BudgetLine("food", "expense", "food", Decimal("410.25")),
        ]
        summary = summarize_budget(lines)
        self.assertEqual(summary["remaining"], Decimal("1589.75"))

    def test_unknown_category_is_invalid(self) -> None:
        line = BudgetLine("mystery", "expense", "secret-category", Decimal("10.00"))
        summary = summarize_budget([line])
        self.assertEqual(summary["status"], "invalid")

    def test_json_report_uses_strings(self) -> None:
        report = build_json_report({"status": "ok", "income": Decimal("10.00"), "category_totals": {"food": Decimal("4.25")}})
        self.assertEqual(report["income"], "10.00")
        self.assertEqual(report["category_totals"]["food"], "4.25")
        self.assertIn("excludes", report["privacy_note"])


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    json_path, markdown_path = write_reports(Path(args.input), Path(args.output_dir))
    print(f"Wrote {json_path}")
    print(f"Wrote {markdown_path}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main(argv=[sys.argv[0]])
    else:
        raise SystemExit(main())