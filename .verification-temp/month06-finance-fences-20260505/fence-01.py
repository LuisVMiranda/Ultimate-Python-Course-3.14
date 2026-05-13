from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re

MONEY_PLACES = Decimal("0.01")
SYMBOL_RE = re.compile(r"^[A-Z][A-Z0-9]{0,9}$")


@dataclass(frozen=True)
class Holding:
    symbol: str
    asset_class: str
    quantity: Decimal
    price: Decimal


def parse_decimal_text(raw: str, field: str) -> Decimal:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError(f"{field} must be decimal text")
    if "," in raw or "$" in raw:
        raise ValueError(f"{field} must not contain currency formatting")
    try:
        value = Decimal(raw)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field} must be decimal text") from exc
    if value <= Decimal("0"):
        raise ValueError(f"{field} must be positive")
    return value


def normalize_symbol(raw: str) -> str:
    symbol = raw.strip().upper()
    if not SYMBOL_RE.fullmatch(symbol):
        raise ValueError("symbol must start with a letter and contain 1-10 uppercase letters or digits")
    return symbol


def build_holding(symbol: str, asset_class: str, quantity: str, price: str) -> Holding:
    clean_class = asset_class.strip().title()
    if clean_class not in {"Stock", "Bond", "Cash", "Fund"}:
        raise ValueError("asset class must be Stock, Bond, Cash, or Fund")
    return Holding(
        symbol=normalize_symbol(symbol),
        asset_class=clean_class,
        quantity=parse_decimal_text(quantity, "quantity"),
        price=parse_decimal_text(price, "price"),
    )


def market_value(holding: Holding) -> Decimal:
    return (holding.quantity * holding.price).quantize(MONEY_PLACES)


def educational_boundary() -> str:
    return "Metrics are observations for fictional data, not investment, tax, banking, or financial advice."


sample = build_holding("pybk", "stock", "12.5", "40.10")
print(sample)
print(market_value(sample))
print(educational_boundary())
