from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

MONEY_PLACES = Decimal("0.01")
PERCENT_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class Holding:
    symbol: str
    asset_class: str
    quantity: Decimal
    price: Decimal


def holding_value(holding: Holding) -> Decimal:
    if holding.quantity <= 0 or holding.price <= 0:
        raise ValueError("quantity and price must be positive")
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
    rows: list[dict[str, str]] = []
    for holding in holdings:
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


def asset_class_weights(holdings: list[Holding]) -> dict[str, str]:
    total = total_value(holdings)
    grouped: dict[str, Decimal] = {}
    for holding in holdings:
        grouped[holding.asset_class] = grouped.get(holding.asset_class, Decimal("0.00")) + holding_value(holding)
    return {name: str(percent(value, total)) for name, value in sorted(grouped.items())}


def concentration_flags(rows: list[dict[str, str]], limit_percent: Decimal) -> list[str]:
    flags: list[str] = []
    for row in rows:
        if Decimal(row["weight_percent"]) > limit_percent:
            flags.append(f"{row['symbol']} is above the {limit_percent}% review threshold")
    return flags


portfolio = [
    Holding("PYBK", "Stock", Decimal("10"), Decimal("50.00")),
    Holding("SAFEB", "Bond", Decimal("20"), Decimal("10.00")),
    Holding("CASH", "Cash", Decimal("100"), Decimal("1.00")),
]

rows = allocation_rows(portfolio)
print(rows)
print(asset_class_weights(portfolio))
print(concentration_flags(rows, Decimal("50.00")))
