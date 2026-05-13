from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

PERCENT_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class PeriodRecord:
    label: str
    begin_value: Decimal
    end_value: Decimal
    net_cash_flow: Decimal
    benchmark_return_percent: Decimal


def parse_decimal(raw: str, field: str, *, positive: bool = False) -> Decimal:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError(f"{field} must be decimal text")
    try:
        value = Decimal(raw)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field} must be decimal text") from exc
    if positive and value <= 0:
        raise ValueError(f"{field} must be positive")
    return value


def build_period(record: dict[str, str]) -> PeriodRecord:
    label = record.get("label", "").strip()
    if not label:
        raise ValueError("label is required")
    return PeriodRecord(
        label=label,
        begin_value=parse_decimal(record.get("begin_value", ""), "begin_value", positive=True),
        end_value=parse_decimal(record.get("end_value", ""), "end_value", positive=True),
        net_cash_flow=parse_decimal(record.get("net_cash_flow", "0"), "net_cash_flow"),
        benchmark_return_percent=parse_decimal(record.get("benchmark_return_percent", "0"), "benchmark_return_percent"),
    )


def period_return_percent(period: PeriodRecord) -> Decimal:
    gain_excluding_cash_flow = period.end_value - period.begin_value - period.net_cash_flow
    return ((gain_excluding_cash_flow / period.begin_value) * Decimal("100")).quantize(PERCENT_PLACES)


def benchmark_gap_percent(period: PeriodRecord) -> Decimal:
    return (period_return_percent(period) - period.benchmark_return_percent).quantize(PERCENT_PLACES)


def summarize_period(period: PeriodRecord) -> dict[str, str]:
    return {
        "label": period.label,
        "period_return_percent": str(period_return_percent(period)),
        "benchmark_return_percent": str(period.benchmark_return_percent.quantize(PERCENT_PLACES)),
        "benchmark_gap_percent": str(benchmark_gap_percent(period)),
        "limitations": "fictional benchmark comparison; not investment advice",
    }


sample = build_period(
    {
        "label": "2026-Q1",
        "begin_value": "1000.00",
        "end_value": "1120.00",
        "net_cash_flow": "50.00",
        "benchmark_return_percent": "5.00",
    }
)

print(summarize_period(sample))
