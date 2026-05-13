# 01 - Portfolio Mental Models And Safety Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a portfolio in plain language.
- Identify holdings, market value, allocation, return, and risk signal.
- Separate educational metrics from financial advice.
- Model a small fictional portfolio with safe Python data types.
- State privacy boundaries for portfolio-like data.

## 🧠 Layman Explanation

A portfolio is a basket of financial items. A portfolio summary is like a receipt for the basket: it can show what is inside, how much each item is worth, and which items take up the most room. It should not tell a person what to buy or sell.

> Key mental model: portfolio code should describe the basket honestly; it should not pretend to be an adviser.

In this course, every portfolio is fictional. The examples teach calculation, validation, testing, reporting, and privacy habits, not investing, banking, tax, or regulated financial advice.

## 🌍 Why This Matters

Finance teams, analysts, reconciliation teams, and fintech engineers often need portfolio-like summaries. They may calculate balances, allocation weights, returns, or risk indicators for internal tools. The professional danger is overclaiming: a metric can be correct and still be misused if the report sounds like a recommendation.

| Term | Plain Meaning | Professional Boundary |
|---|---|---|
| Holding | One item in the basket | Validate symbol, quantity, price, and asset class |
| Market value | Estimated value now | Requires source, date, and assumptions |
| Allocation | Share of the basket | Useful for concentration review |
| Return | Change over time | Must account for deposits and withdrawals |
| Risk signal | Warning-like metric | Observation, not a prediction |

## 📚 Concept Walkthrough

A beginner-friendly portfolio model starts with three questions:

| Question | Example | Why It Matters |
|---|---|---|
| What do we own? | `PYBK`, `SAFEBOND` | Symbols and names can expose private strategy |
| What is it worth? | quantity times price | Money-like calculations need `Decimal` |
| How should we describe it? | educational summary | Reports must avoid advice-like language |

This lesson uses `dataclass` records because they make the fields visible and testable. The class is frozen so each holding behaves like a snapshot, not a mutable account object.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Calling a metric a recommendation | Overstates what the code can know | Use observation language |
| Parsing money with `float` | Binary rounding can distort cents | Use `Decimal` from strings |
| Accepting any symbol text | Bad inputs leak into reports | Normalize and allowlist shape |
| Logging raw holdings | Portfolio details may be sensitive | Minimize report fields |
| Mixing real and fictional data | Learners may mistake examples for advice | Label fixtures clearly |

## 💡 Reminder

Portfolio code earns trust by being explicit about fields, assumptions, and limits.

## 🧼 Clean-Code Lens

- Keep data records small and named.
- Parse `Decimal` from text, not from `float`.
- Validate symbols before they enter reports.
- Keep advice boundaries in report metadata.
- Treat holdings as private even when the fixture is fictional.

## 🧪 Practice Tasks

1. Add an `issuer_name` field but exclude it from the public report.
2. Add validation for a `Fund` holding.
3. Add a rejected example for a symbol containing a space.
4. Write a one-paragraph no-advice statement for a portfolio README.
5. Explain why `Holding` is frozen in this lesson.

## ✅ Knowledge Check

1. What is a portfolio in plain language?
2. Why should a portfolio metric not be written as advice?
3. Why does the example parse `Decimal` from text?
4. What private details can a holding reveal?
5. What does symbol normalization protect?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: basket, observation, Decimal from string, privacy, validation
  WATCH: advice-like wording, float rounding, raw symbols
END

PRACTICE
BEGIN
  ADD: optional private field, Fund case, invalid-symbol test
  DOCUMENT: fictional data, no-advice limits, immutable snapshot
END
```

## 🔗 Resources

- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Official Python `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Investor.gov glossary: Portfolio](https://www.investor.gov/introduction-investing/investing-basics/glossary/portfolio)

## 🧭 Takeaways

- A portfolio summary describes holdings and assumptions; it does not advise.
- Money-like values should use `Decimal` from clean text input.
- Privacy and no-advice language are part of correct finance software.
