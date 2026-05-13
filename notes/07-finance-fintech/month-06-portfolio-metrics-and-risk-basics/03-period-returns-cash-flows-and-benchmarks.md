# 03 - Period Returns, Cash Flows, And Benchmarks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Calculate a simple period return from beginning value, ending value, and net cash flow.
- Explain why deposits and withdrawals change return interpretation.
- Compare a portfolio return to a fictional benchmark without giving advice.
- Validate period records before calculating.
- Test financial edge cases deterministically.

## 🧠 Layman Explanation

If your wallet grows from 100 dollars to 130 dollars, you did not necessarily earn 30 dollars. Maybe you added 20 dollars yourself. Portfolio returns have the same problem: the code must separate value change from cash moving in or out.

> Key mental model: returns should measure performance, not confuse deposits with gains.

## 🌍 Why This Matters

Portfolio reports often compare a portfolio to a benchmark, such as a broad market index or an internal target. The comparison can be useful, but it can also mislead if cash flows, dates, and data sources are unclear. This lesson keeps the benchmark fictional and the language educational.

| Field | Meaning | Validation Rule |
|---|---|---|
| `begin_value` | Portfolio value at start | Positive decimal text |
| `end_value` | Portfolio value at end | Positive decimal text |
| `net_cash_flow` | Deposits minus withdrawals | Decimal text, can be negative |
| `benchmark_return_percent` | Fictional comparison return | Decimal text, observation only |

## 📚 Concept Walkthrough

A beginner version of contribution-adjusted period return is:

```text
(ending value - beginning value - net cash flow) / beginning value
```

This is not a full institutional performance methodology. It is a practical teaching model that helps learners avoid the most common mistake: counting deposits as investment gains.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Counting deposits as gains | Return is overstated | Subtract net cash flow |
| Hiding benchmark source | Comparison may look authoritative | Label benchmark as fictional or sourced |
| Allowing zero beginning value | Return division breaks | Require positive start value |
| Using one period as a forecast | Past data is not a guarantee | Say observation, not prediction |
| Comparing mismatched dates | Gap is meaningless | Match period labels and dates |

## 💡 Reminder

A benchmark gap is a comparison for review, not a verdict on what someone should do.

## 🧼 Clean-Code Lens

- Validate period records before calculation.
- Keep formula functions pure and testable.
- Store percentages as text in JSON reports.
- Label benchmark limitations near the metric.
- Use fictional fixtures unless a later professional workflow has authorized data access.

## 🧪 Practice Tasks

1. Add a test where `net_cash_flow` is negative.
2. Add start and end dates to the period record.
3. Reject a benchmark label that is missing or blank.
4. Write a report sentence that avoids prediction language.
5. Add a second period and average the two returns.

## ✅ Knowledge Check

1. Why does the formula subtract net cash flow?
2. Why must beginning value be positive?
3. What does a benchmark gap compare?
4. Why should benchmark language avoid advice?
5. Which edge case should be tested for withdrawals?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: deposits, withdrawals, positive denominator, benchmark comparison
  WATCH: advice language, date mismatch, fictional source
END

PRACTICE
BEGIN
  ADD: negative cash flow test, dates, benchmark label validation
  WRITE: observation-only sentence, multi-period average
END
```

## 🔗 Resources

- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Official Python `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Investor.gov investing basics](https://www.investor.gov/introduction-investing/investing-basics)

## 🧭 Takeaways

- Returns should not confuse deposits with performance.
- Benchmarks need clear source and date context.
- Financial comparisons should be written as observations, not advice.
