# 04 - Risk Signals, Volatility, And Drawdown

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain volatility and drawdown in beginner-friendly language.
- Calculate simple volatility from a list of period returns.
- Calculate maximum drawdown from portfolio values.
- Label risk metrics as educational signals, not predictions.
- Keep risk examples bounded and deterministic.

## 🧠 Layman Explanation

Risk signals are like dashboard warning lights. They can say "this ride has been bumpy" or "this portfolio fell from a high point," but they cannot promise what happens next.

> Key mental model: risk metrics summarize past movement; they do not predict the future.

## 🌍 Why This Matters

Portfolio teams use risk summaries to review volatility, drawdowns, and concentration. For beginner Python learners, the goal is not advanced quantitative finance. The goal is to calculate simple signals correctly, name their limits, and avoid advice-like claims.

| Signal | Plain Meaning | Limitation |
|---|---|---|
| Volatility | How spread out returns are | Needs enough periods to be meaningful |
| Drawdown | Drop from a previous high | Describes a past decline |
| Worst period | Largest period loss | Does not forecast future loss |
| Concentration | Too much exposure in one place | Threshold depends on policy |

## 📚 Concept Walkthrough

This lesson uses `statistics.stdev` for a simple sample standard deviation. It converts `Decimal` values to `float` only for the statistical helper, then returns a rounded `Decimal` for reporting. In higher-stakes systems, teams may use specialized finance libraries and documented methodology. Here, the teaching goal is clarity.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Calling risk a prediction | Misleads the reader | Say historical signal |
| Using one return for volatility | Spread cannot be measured | Require at least two returns |
| Allowing negative portfolio values | Drawdown math breaks | Validate positive values |
| Hiding methodology | Reviewers cannot reproduce metrics | Document formula and data |
| Mixing real client data into examples | Privacy and compliance risk | Use fictional fixtures |

## 💡 Reminder

Risk signals should help a reviewer ask better questions, not make decisions for them.

## 🧼 Clean-Code Lens

- Put formulas in small pure functions.
- Validate enough data exists before calculating.
- Round only for reporting.
- Keep limitations next to the metric.
- Add tests for flat, rising, falling, and invalid series.

## 🧪 Practice Tasks

1. Add a function for the worst single period return.
2. Add a test for a flat portfolio with zero drawdown.
3. Add a test for a one-item return list.
4. Add a `methodology` field to `risk_summary`.
5. Write a warning sentence that avoids prediction language.

## ✅ Knowledge Check

1. What does volatility describe in plain language?
2. What does drawdown measure?
3. Why is one return not enough for volatility?
4. Why are risk metrics not forecasts?
5. What should a methodology field include?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: spread, previous high, minimum data, historical signal
  WATCH: forecast language, methodology, positive values
END

PRACTICE
BEGIN
  ADD: worst-period function, flat-series test, one-return failure
  DOCUMENT: formula, limitations, fictional data
END
```

## 🔗 Resources

- [Official Python `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Investor.gov glossary: Risk](https://www.investor.gov/introduction-investing/investing-basics/glossary/risk)

## 🧭 Takeaways

- Volatility and drawdown are historical review signals.
- Small validation rules prevent misleading risk reports.
- Every risk metric needs methodology and limitation text.
