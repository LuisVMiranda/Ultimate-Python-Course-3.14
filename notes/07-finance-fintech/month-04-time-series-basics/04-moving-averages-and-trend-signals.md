# 04 - Moving Averages and Trend Signals

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a moving average in plain language.
- Calculate a simple moving average over monthly totals.
- Use a bounded window instead of unbounded history.
- Label trend signals without overclaiming.
- Recognize why simple trends are not forecasts.

## 🧠 Layman Explanation

A moving average smooths a bumpy line. Instead of reacting to one high month, it looks at a small recent window, such as the last three months, and calculates their average.

If a month had a one-time annual fee, the moving average keeps that spike visible but less dramatic.

> Key mental model: a moving average is a smoothing tool, not a crystal ball.

## 🌍 Why This Matters

Expense trends can be noisy. Groceries, utilities, insurance, travel, and medical costs may jump for ordinary reasons. A simple moving average helps a report avoid overreacting to one month while still showing recent direction.

| Signal | What It Can Say | What It Cannot Say |
|---|---|---|
| Current total | What happened this month | Whether the spending was wise |
| Moving average | Recent smoothed level | The guaranteed future |
| Above average | Current is higher than recent average | The cause of the increase |
| Below average | Current is lower than recent average | Whether behavior improved |

## 📚 Concept Walkthrough

A moving-average window should be explicit. For beginner reports, three periods is easy to understand.

| Window | Example Use | Tradeoff |
|---:|---|---|
| 2 months | Quick recent comparison | Sensitive to spikes |
| 3 months | Balanced beginner default | Needs three periods before it starts |
| 6 months | Smoother view | Slower to reflect recent changes |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

MONEY_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class MovingAveragePoint:
    month: str
    total: Decimal
    average: Decimal | None
    signal: str


def moving_average_points(monthly_totals: dict[str, Decimal], window: int = 3) -> list[MovingAveragePoint]:
    if window < 2:
        raise ValueError("window must be at least 2")

    points: list[MovingAveragePoint] = []
    ordered_months = sorted(monthly_totals)
    for index, month in enumerate(ordered_months):
        total = monthly_totals[month]
        if index + 1 < window:
            points.append(MovingAveragePoint(month, total, None, "not enough history"))
            continue

        window_months = ordered_months[index + 1 - window : index + 1]
        window_total = sum((monthly_totals[item] for item in window_months), Decimal("0.00"))
        average = (window_total / Decimal(window)).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)
        if total > average:
            signal = "above moving average"
        elif total < average:
            signal = "below moving average"
        else:
            signal = "matches moving average"
        points.append(MovingAveragePoint(month, total, average, signal))
    return points


totals = {
    "2026-01": Decimal("420.00"),
    "2026-02": Decimal("460.00"),
    "2026-03": Decimal("520.00"),
    "2026-04": Decimal("480.00"),
}

for point in moving_average_points(totals):
    print(point.month, point.average, point.signal)
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Treating averages as predictions | Learners may overtrust output | Say "recent average", not "forecast" |
| Starting before enough history exists | Early results are unstable | Mark early periods as insufficient history |
| Using an invisible window | Reviewers cannot interpret the signal | Store or print the window size |
| Averaging `float` values | Money precision can drift | Average `Decimal` totals |
| Ignoring one-time events | A spike may have a known cause | Keep the report factual and reviewable |

## 💡 Reminder

Moving averages are summaries of past data. They do not know why spending changed.

## 🧼 Clean-Code Lens

- Validate the moving-average window.
- Sort period keys before calculating a sequence.
- Return `None` when there is not enough history.
- Keep signals neutral and explainable.
- Use bounded windows so local examples stay lightweight.

## 🧪 Practice Tasks

1. Change the moving-average window to `2` and compare the output.
2. Add `2026-05` to the sample totals.
3. Write one sentence explaining why the first two months have no three-month average.
4. Add a test idea for `window=1`.
5. Rename `signal` values to make them shorter while keeping them neutral.

## ✅ Knowledge Check

1. What does a moving average smooth?
2. Why does a three-month average need three periods before it starts?
3. Why is a moving average not a forecast?
4. Why should the window size be visible or documented?
5. What type should hold monthly money totals in this course?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: smoothing, bounded window, insufficient history
  WATCH: forecast overclaim, Decimal totals
END

PRACTICE
BEGIN
  MODIFY: window, monthly totals, signal labels
  TEST: invalid window, early periods
END
```

## 🔗 Resources

- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Official Python `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)

## 🧭 Takeaways

- Moving averages smooth recent history.
- Early periods need honest "not enough history" labels.
- Trend signals should be descriptive, not predictive.
