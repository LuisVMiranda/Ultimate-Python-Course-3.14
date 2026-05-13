from __future__ import annotations

import argparse
import csv
import json
import sys
import unittest
from dataclasses import asdict, dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from html import escape
from pathlib import Path


CENT = Decimal("0.01")
REQUIRED_COLUMNS = {"posted_on", "category", "amount", "currency", "description"}


@dataclass(frozen=True)
class Transaction:
    posted_on: date
    category: str
    amount: Decimal
    currency: str


@dataclass(frozen=True)
class MonthlyReport:
    period: str
    currency: str
    income: str
    expenses: str
    net_flow: str
    category_expenses: dict[str, str]
    record_count: int
    source_name: str
    signals: list[dict[str, str]]
    disclaimer: str


def parse_money(raw: str) -> Decimal:
    try:
        return Decimal(raw).quantize(CENT)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid money value: {raw!r}") from exc


def parse_month(raw: str) -> tuple[int, int]:
    try:
        parsed = date.fromisoformat(f"{raw}-01")
    except ValueError as exc:
        raise ValueError("Month must use YYYY-MM format.") from exc
    return parsed.year, parsed.month


def normalize_category(raw: str) -> str:
    category = raw.strip().title()
    if not category:
        raise ValueError("Category is required.")
    return category


def transaction_from_row(row: dict[str, str], expected_currency: str) -> Transaction:
    posted_on = date.fromisoformat(row["posted_on"])
    currency = row["currency"].strip().upper()
    if currency != expected_currency:
        raise ValueError(f"Unexpected currency {currency!r}; expected {expected_currency!r}.")
    return Transaction(
        posted_on=posted_on,
        category=normalize_category(row["category"]),
        amount=parse_money(row["amount"]),
        currency=currency,
    )


def read_transactions(path: Path, expected_currency: str) -> list[Transaction]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or [])
        missing = REQUIRED_COLUMNS - fieldnames
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
        return [transaction_from_row(row, expected_currency) for row in reader]


def money_text(value: Decimal) -> str:
    return str(value.quantize(CENT))


def build_signals(income: Decimal, expenses: Decimal, net_flow: Decimal, record_count: int) -> list[dict[str, str]]:
    signals: list[dict[str, str]] = []
    if record_count == 0:
        signals.append({
            "code": "empty_period",
            "severity": "review",
            "message": "No records were included for this report period.",
        })
    if income > 0 and (expenses / income) >= Decimal("0.80"):
        signals.append({
            "code": "expense_ratio_review",
            "severity": "review",
            "message": "Expenses are at or above the selected 80 percent review threshold.",
        })
    if net_flow < 0:
        signals.append({
            "code": "negative_net_flow",
            "severity": "review",
            "message": "Net flow is negative for this report period.",
        })
    if not signals:
        signals.append({
            "code": "no_review_signal",
            "severity": "info",
            "message": "No configured review thresholds were triggered.",
        })
    return signals


def build_monthly_report(
    transactions: list[Transaction],
    year: int,
    month: int,
    currency: str,
    source_name: str,
) -> MonthlyReport:
    income = Decimal("0.00")
    expenses = Decimal("0.00")
    category_expenses: dict[str, Decimal] = {}
    record_count = 0

    for transaction in transactions:
        if (transaction.posted_on.year, transaction.posted_on.month) != (year, month):
            continue
        record_count += 1
        if transaction.amount >= 0:
            income += transaction.amount
        else:
            expense = abs(transaction.amount)
            expenses += expense
            category_expenses[transaction.category] = category_expenses.get(transaction.category, Decimal("0.00")) + expense

    net_flow = income - expenses
    formatted_categories = {
        category: money_text(total)
        for category, total in sorted(category_expenses.items())
    }
    return MonthlyReport(
        period=f"{year:04d}-{month:02d}",
        currency=currency,
        income=money_text(income),
        expenses=money_text(expenses),
        net_flow=money_text(net_flow),
        category_expenses=formatted_categories,
        record_count=record_count,
        source_name=Path(source_name).name,
        signals=build_signals(income, expenses, net_flow, record_count),
        disclaimer="Educational report only. This is not financial, tax, banking, or investment advice.",
    )


def write_json_report(report: MonthlyReport, path: Path) -> None:
    path.write_text(json.dumps(asdict(report), indent=2, sort_keys=True), encoding="utf-8")


def render_html_report(report: MonthlyReport) -> str:
    rows = "\n".join(
        f"<tr><td>{escape(category)}</td><td>{escape(total)}</td></tr>"
        for category, total in report.category_expenses.items()
    )
    signals = "\n".join(
        f"<li>{escape(signal['severity'])}: {escape(signal['code'])} - {escape(signal['message'])}</li>"
        for signal in report.signals
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Monthly Finance Report {escape(report.period)}</title>
</head>
<body>
  <h1>Monthly Finance Report {escape(report.period)}</h1>
  <p>Currency: {escape(report.currency)}</p>
  <p>Source: {escape(report.source_name)}</p>
  <ul>
    <li>Income: {escape(report.income)}</li>
    <li>Expenses: {escape(report.expenses)}</li>
    <li>Net flow: {escape(report.net_flow)}</li>
    <li>Included records: {report.record_count}</li>
  </ul>
  <h2>Category Expenses</h2>
  <table>
    <thead><tr><th>Category</th><th>Total</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
  <h2>Review Signals</h2>
  <ul>
{signals}
  </ul>
  <p>{escape(report.disclaimer)}</p>
</body>
</html>"""


def write_html_report(report: MonthlyReport, path: Path) -> None:
    path.write_text(render_html_report(report), encoding="utf-8")


def run_report(input_path: Path, month: str, currency: str, json_output: Path, html_output: Path) -> MonthlyReport:
    expected_currency = currency.upper()
    year, month_number = parse_month(month)
    transactions = read_transactions(input_path, expected_currency)
    report = build_monthly_report(transactions, year, month_number, expected_currency, input_path.name)
    write_json_report(report, json_output)
    write_html_report(report, html_output)
    return report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build a fictional monthly finance report.")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--month", required=True, help="Report month in YYYY-MM format.")
    parser.add_argument("--currency", default="USD")
    parser.add_argument("--json-output", required=True, type=Path)
    parser.add_argument("--html-output", required=True, type=Path)
    return parser


class MonthlyFinanceReportTests(unittest.TestCase):
    def test_build_report_totals_and_minimizes_source(self) -> None:
        transactions = [
            Transaction(date(2026, 4, 1), "Salary", Decimal("3200.00"), "USD"),
            Transaction(date(2026, 4, 2), "Rent", Decimal("-1250.00"), "USD"),
            Transaction(date(2026, 4, 3), "Groceries", Decimal("-75.50"), "USD"),
            Transaction(date(2026, 5, 1), "Rent", Decimal("-999.00"), "USD"),
        ]

        report = build_monthly_report(transactions, 2026, 4, "USD", r"C:\private\transactions.csv")

        self.assertEqual(report.income, "3200.00")
        self.assertEqual(report.expenses, "1325.50")
        self.assertEqual(report.net_flow, "1874.50")
        self.assertEqual(report.category_expenses["Rent"], "1250.00")
        self.assertEqual(report.source_name, "transactions.csv")

    def test_html_escapes_category_names(self) -> None:
        report = MonthlyReport(
            period="2026-04",
            currency="USD",
            income="10.00",
            expenses="1.00",
            net_flow="9.00",
            category_expenses={"<Rent>": "1.00"},
            record_count=1,
            source_name="sample.csv",
            signals=[],
            disclaimer="Educational only.",
        )

        html = render_html_report(report)

        self.assertIn("&lt;Rent&gt;", html)
        self.assertNotIn("<td><Rent></td>", html)

    def test_empty_period_gets_review_signal(self) -> None:
        report = build_monthly_report([], 2026, 4, "USD", "sample.csv")

        self.assertEqual(report.signals[0]["code"], "empty_period")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    run_report(args.input, args.month, args.currency, args.json_output, args.html_output)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main(argv=[sys.argv[0]])
    else:
        main()
