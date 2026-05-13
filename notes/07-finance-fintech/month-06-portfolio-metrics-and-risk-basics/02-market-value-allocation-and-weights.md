# 02 - Market Value, Allocation, And Weights

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Calculate market value for each holding.
- Calculate allocation weights for a portfolio.
- Group allocations by asset class.
- Detect simple concentration warnings.
- Keep allocation reports readable and privacy-aware.

## 🧠 Layman Explanation

Allocation answers, "How much room does each item take in the basket?" If one holding is worth 60% of the basket, the portfolio depends heavily on that holding. The code is not saying that 60% is good or bad for every person; it is only pointing out concentration.

> Key mental model: allocation is a map of exposure, not a command to rebalance.

## 🌍 Why This Matters

Operations analysts, portfolio support teams, and fintech dashboards frequently need allocation summaries. A small bug in weights can make a concentrated portfolio look balanced. A careless report can expose symbols or imply advice.

| Metric | Formula | Report Use |
|---|---|---|
| Holding value | quantity times price | Show each holding's estimated size |
| Holding weight | holding value divided by total value | Find dominant holdings |
| Asset-class weight | class value divided by total value | Review broad exposure |
| Concentration flag | weight above policy threshold | Surface review items |

## 📚 Concept Walkthrough

This lesson calculates weights with `Decimal`. Percentages are rounded for display only; the calculation keeps the original values as long as possible.

| Step | Function | Clean-Code Habit |
|---|---|---|
| Value holdings | `holding_value` | One responsibility |
| Sum portfolio | `total_value` | Reject empty/zero portfolio |
| Calculate weights | `allocation_rows` | Keep rows structured |
| Group classes | `asset_class_weights` | Reuse the same value logic |

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Rounding before summing | Weights may not match the portfolio | Round only for display |
| Ignoring zero totals | Division errors or misleading reports | Reject empty/zero portfolios |
| Treating flags as advice | Concentration depends on context | Use "review threshold" wording |
| Grouping by raw user text | Duplicate classes like `stock` and `Stock` | Normalize input before grouping |
| Printing every private detail | Reports can leak strategy | Report only needed fields |

## 💡 Reminder

Allocation flags should say "review this exposure," not "change this portfolio."

## 🧼 Clean-Code Lens

- Keep value calculation separate from reporting.
- Return structured rows rather than formatted paragraphs.
- Use one percentage helper so rounding is consistent.
- Use neutral flag text.
- Keep privacy-sensitive fields out of public summaries.

## 🧪 Practice Tasks

1. Add a maximum asset-class threshold check.
2. Sort allocation rows from largest to smallest weight.
3. Add a test for a zero-value portfolio.
4. Add a `report_symbol` function that masks symbols after three characters.
5. Explain why thresholds should be configurable.

## ✅ Knowledge Check

1. What does allocation weight measure?
2. Why should code reject a zero total portfolio?
3. Why does the lesson round percentages only for output?
4. What is the difference between a concentration flag and advice?
5. Which fields should be minimized in a public report?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: part over whole, zero division, display rounding
  WATCH: neutral wording, privacy minimization
END

PRACTICE
BEGIN
  ADD: class threshold, descending sort, zero-total test
  CONSIDER: masked symbols, configurable policy
END
```

## 🔗 Resources

- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Official Python `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Investor.gov glossary: Asset Allocation](https://www.investor.gov/introduction-investing/investing-basics/glossary/asset-allocation)
- [Investor.gov glossary: Diversification](https://www.investor.gov/introduction-investing/investing-basics/glossary/diversification)

## 🧭 Takeaways

- Allocation shows portfolio exposure by holding or group.
- Concentration flags are review prompts, not recommendations.
- `Decimal` keeps financial percentages explicit and testable.
