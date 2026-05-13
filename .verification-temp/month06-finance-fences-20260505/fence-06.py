from __future__ import annotations

import argparse
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
import shutil
from statistics import stdev
import unittest

MONEY_PLACES = Decimal("0.01")
PERCENT_PLACES = Decimal("0.01")
SYMBOL_RE = re.compile(r"^[A-Z][A-Z0-9]{0,9}$")


@dataclass(frozen=True)
class Holding:
    symbol: str
    asset_class: str
    quantity: Decimal
    price: Decimal


@dataclass(frozen=True)
class PeriodRecord:
    label: str
    begin_value: Decimal
    end_value: Decimal
    net_cash_flow: Decimal
    benchmark_return_percent: Decimal


def parse_decimal(raw: object, field: str, *, positive: bool = False) -> Decimal:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError(f"{field} must be decimal text")
    if "," in raw or "$" in raw:
        raise ValueError(f"{field} must not contain currency formatting")
    try:
        value = Decimal(raw)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field} must be decimal text") from exc
    if positive and value <= 0:
        raise ValueError(f"{field} must be positive")
    return value


def parse_symbol(raw: object) -> str:
    if not isinstance(raw, str):
        raise ValueError("symbol must be text")
    symbol = raw.strip().upper()
    if not SYMBOL_RE.fullmatch(symbol):
        raise ValueError("symbol must start with a letter and contain 1-10 uppercase letters or digits")
    return symbol


def parse_asset_class(raw: object) -> str:
    if not isinstance(raw, str):
        raise ValueError("asset_class must be text")
    clean = raw.strip().title()
    if clean not in {"Stock", "Bond", "Cash", "Fund"}:
        raise ValueError("asset_class must be Stock, Bond, Cash, or Fund")
    return clean


def load_json_object(path: Path) -> dict[str, object]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def parse_holding(row: object) -> Holding:
    if not isinstance(row, dict):
        raise ValueError("holding row must be an object")
    return Holding(
        symbol=parse_symbol(row.get("symbol")),
        asset_class=parse_asset_class(row.get("asset_class")),
        quantity=parse_decimal(row.get("quantity"), "quantity", positive=True),
        price=parse_decimal(row.get("price"), "price", positive=True),
    )


def parse_period(row: object) -> PeriodRecord:
    if not isinstance(row, dict):
        raise ValueError("period row must be an object")
    label = row.get("label")
    if not isinstance(label, str) or not label.strip():
        raise ValueError("period label is required")
    return PeriodRecord(
        label=label.strip(),
        begin_value=parse_decimal(row.get("begin_value"), "begin_value", positive=True),
        end_value=parse_decimal(row.get("end_value"), "end_value", positive=True),
        net_cash_flow=parse_decimal(row.get("net_cash_flow", "0"), "net_cash_flow"),
        benchmark_return_percent=parse_decimal(row.get("benchmark_return_percent", "0"), "benchmark_return_percent"),
    )


def holding_value(holding: Holding) -> Decimal:
    return (holding.quantity * holding.price).quantize(MONEY_PLACES)


def total_value(holdings: list[Holding]) -> Decimal:
    total = sum((holding_value(item) for item in holdings), Decimal("0.00"))
    if total <= Decimal("0.00"):
        raise ValueError("portfolio total must be positive")
    return total


def percent(part: Decimal, whole: Decimal) -> Decimal:
    if whole <= 0:
        raise ValueError("whole must be positive")
    return ((part / whole) * Decimal("100")).quantize(PERCENT_PLACES)


def allocation_rows(holdings: list[Holding]) -> list[dict[str, str]]:
    total = total_value(holdings)
    rows = []
    for holding in sorted(holdings, key=holding_value, reverse=True):
        value = holding_value(holding)
        rows.append(
            {
                "symbol": holding.symbol,
                "asset_class": holding.asset_class,
                "market_value": str(value),
                "weight_percent": str(percent(value, total)),
            }
        )
    return rows


def period_return_percent(period: PeriodRecord) -> Decimal:
    gain_excluding_cash_flow = period.end_value - period.begin_value - period.net_cash_flow
    return percent(gain_excluding_cash_flow, period.begin_value)


def concentration_flags(rows: list[dict[str, str]], limit_percent: Decimal) -> list[str]:
    return [
        f"{row['symbol']} is above the {limit_percent}% review threshold"
        for row in rows
        if Decimal(row["weight_percent"]) > limit_percent
    ]


def maximum_drawdown_percent(values: list[Decimal]) -> Decimal:
    if not values:
        raise ValueError("at least one portfolio value is required")
    peak = values[0]
    max_drawdown = Decimal("0.00")
    for value in values:
        if value <= 0:
            raise ValueError("portfolio values must be positive")
        if value > peak:
            peak = value
        drawdown = percent(peak - value, peak)
        if drawdown > max_drawdown:
            max_drawdown = drawdown
    return max_drawdown


def volatility_percent(returns: list[Decimal]) -> Decimal:
    if len(returns) < 2:
        return Decimal("0.00")
    return Decimal(str(stdev(float(item) for item in returns))).quantize(PERCENT_PLACES)


def risk_summary(periods: list[PeriodRecord]) -> dict[str, str]:
    returns = [period_return_percent(item) for item in periods]
    values = [item.end_value for item in periods]
    return {
        "volatility_percent": str(volatility_percent(returns)),
        "maximum_drawdown_percent": str(maximum_drawdown_percent(values)),
        "methodology": "simple educational return, sample volatility, and historical drawdown",
        "limitations": "fictional historical signals only; not forecasts or advice",
    }


def mask_owner(owner: str) -> str:
    clean = owner.strip()
    if len(clean) < 2:
        return "redacted"
    return f"{clean[0]}***{clean[-1]}"


def build_report(owner: str, holdings: list[Holding], periods: list[PeriodRecord]) -> dict[str, object]:
    rows = allocation_rows(holdings)
    returns = [
        {
            "label": period.label,
            "return_percent": str(period_return_percent(period)),
            "benchmark_return_percent": str(period.benchmark_return_percent.quantize(PERCENT_PLACES)),
        }
        for period in periods
    ]
    return {
        "metadata": {
            "owner": mask_owner(owner),
            "purpose": "educational fictional portfolio summary",
            "limitations": "not investment, tax, banking, or financial advice",
        },
        "portfolio": {
            "total_value": str(total_value(holdings)),
            "allocations": rows,
            "concentration_flags": concentration_flags(rows, Decimal("50.00")),
        },
        "returns": returns,
        "risk": risk_summary(periods),
    }


def write_portfolio_summary(holdings_path: Path, periods_path: Path, output_path: Path) -> dict[str, object]:
    holdings_payload = load_json_object(holdings_path)
    periods_payload = load_json_object(periods_path)
    owner = holdings_payload.get("owner", "redacted")
    if not isinstance(owner, str):
        raise ValueError("owner must be text")
    holdings_raw = holdings_payload.get("holdings")
    periods_raw = periods_payload.get("periods")
    if not isinstance(holdings_raw, list) or not isinstance(periods_raw, list):
        raise ValueError("holdings and periods must be lists")
    holdings = [parse_holding(row) for row in holdings_raw]
    periods = [parse_period(row) for row in periods_raw]
    if not holdings or not periods:
        raise ValueError("holdings and periods cannot be empty")
    report = build_report(owner, holdings, periods)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build a fictional portfolio summary report.")
    parser.add_argument("--holdings", required=True, type=Path)
    parser.add_argument("--periods", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = write_portfolio_summary(args.holdings, args.periods, args.output)
    print(f"wrote portfolio report for {report['metadata']['owner']} to {args.output}")
    return 0


class PortfolioSummaryToolTests(unittest.TestCase):
    def test_writes_report_with_allocation_returns_and_risk(self) -> None:
        workspace = Path(".verification-temp") / "portfolio-summary-capstone"
        if workspace.exists():
            shutil.rmtree(workspace)
        workspace.mkdir(parents=True)
        holdings_path = workspace / "holdings.json"
        periods_path = workspace / "periods.json"
        output_path = workspace / "report.json"
        holdings_path.write_text(
            json.dumps(
                {
                    "owner": "Riley Stone",
                    "account_number": "should-not-appear",
                    "holdings": [
                        {"symbol": "PYBK", "asset_class": "Stock", "quantity": "10", "price": "60.00"},
                        {"symbol": "SAFEB", "asset_class": "Bond", "quantity": "20", "price": "10.00"},
                        {"symbol": "CASH", "asset_class": "Cash", "quantity": "100", "price": "1.00"},
                    ],
                }
            ),
            encoding="utf-8",
        )
        periods_path.write_text(
            json.dumps(
                {
                    "periods": [
                        {
                            "label": "2026-Q1",
                            "begin_value": "800.00",
                            "end_value": "850.00",
                            "net_cash_flow": "20.00",
                            "benchmark_return_percent": "3.00",
                        },
                        {
                            "label": "2026-Q2",
                            "begin_value": "850.00",
                            "end_value": "900.00",
                            "net_cash_flow": "0.00",
                            "benchmark_return_percent": "4.00",
                        },
                    ]
                }
            ),
            encoding="utf-8",
        )

        report = write_portfolio_summary(holdings_path, periods_path, output_path)
        report_text = output_path.read_text(encoding="utf-8")

        self.assertEqual(report["metadata"]["owner"], "R***e")
        self.assertEqual(report["portfolio"]["total_value"], "900.00")
        self.assertEqual(report["portfolio"]["allocations"][0]["symbol"], "PYBK")
        self.assertEqual(report["returns"][0]["return_percent"], "3.75")
        self.assertIn("PYBK is above", report["portfolio"]["concentration_flags"][0])
        self.assertNotIn("account_number", report_text)
        self.assertIn("not investment", report["metadata"]["limitations"])

    def test_invalid_symbol_fails_before_report(self) -> None:
        with self.assertRaises(ValueError):
            parse_holding({"symbol": "BAD SYMBOL", "asset_class": "Stock", "quantity": "1", "price": "10"})


if __name__ == "__main__":
    unittest.main()
