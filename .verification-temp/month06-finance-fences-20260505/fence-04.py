from __future__ import annotations

from decimal import Decimal
from statistics import stdev

PERCENT_PLACES = Decimal("0.01")


def quantized_percent(value: Decimal) -> Decimal:
    return value.quantize(PERCENT_PLACES)


def simple_volatility_percent(returns: list[Decimal]) -> Decimal:
    if len(returns) < 2:
        raise ValueError("at least two returns are required")
    volatility = Decimal(str(stdev(float(item) for item in returns)))
    return quantized_percent(volatility)


def maximum_drawdown_percent(values: list[Decimal]) -> Decimal:
    if not values:
        raise ValueError("at least one value is required")
    peak = values[0]
    max_drawdown = Decimal("0.00")
    for value in values:
        if value <= 0:
            raise ValueError("portfolio values must be positive")
        if value > peak:
            peak = value
        drawdown = ((peak - value) / peak) * Decimal("100")
        if drawdown > max_drawdown:
            max_drawdown = drawdown
    return quantized_percent(max_drawdown)


def risk_summary(returns: list[Decimal], values: list[Decimal]) -> dict[str, str]:
    return {
        "volatility_percent": str(simple_volatility_percent(returns)),
        "maximum_drawdown_percent": str(maximum_drawdown_percent(values)),
        "limitations": "risk signals summarize fictional historical data; they are not forecasts or advice",
    }


period_returns = [Decimal("2.50"), Decimal("-1.00"), Decimal("3.00"), Decimal("-2.00")]
portfolio_values = [Decimal("1000"), Decimal("1030"), Decimal("990"), Decimal("1060"), Decimal("1010")]

print(risk_summary(period_returns, portfolio_values))
