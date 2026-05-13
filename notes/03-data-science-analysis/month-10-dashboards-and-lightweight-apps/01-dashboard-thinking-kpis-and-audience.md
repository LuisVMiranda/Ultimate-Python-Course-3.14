# Dashboard Thinking, KPIs, And Audience

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what makes a dashboard different from a one-time analysis.
- Choose KPIs that support a specific decision.
- Separate vanity metrics from operational metrics.
- Build a small KPI summary from tabular data.
- Describe dashboard risks before publishing numbers.

## 🧠 Layman Explanation

A dashboard is like the instrument panel in a car. It does not show every bolt in the engine. It shows the few signals the driver needs right now: speed, fuel, warning lights, and direction. A business dashboard should work the same way. It should show the few numbers that help a real person decide what to do next.

> Key mental model: a dashboard is not a data dump; it is a decision surface.

## 🌍 Why This Matters

Analysts often get asked to "make a dashboard" before anyone defines the decision. That leads to crowded pages, misleading totals, and metrics that look impressive but do not change behavior. In real jobs, a strong analyst asks who will use the dashboard, what decision they make, how often they need it, and what risk appears when the number is wrong.

This month stays lightweight. We will generate static HTML and JSON artifacts with Python, pandas, and the standard library before reaching for heavier dashboard frameworks.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Question |
|---|---|---|
| Audience | The person using the dashboard | What decision do they own? |
| KPI | A key performance indicator | Does this metric trigger action? |
| Grain | One row's meaning | Is this row a day, customer, order, or ticket? |
| Freshness | How current the data is | Is yesterday good enough? |
| Threshold | A boundary for concern | When should someone investigate? |

Good dashboards usually answer three questions:

1. What happened?
2. Is it good, bad, or uncertain?
3. What should be checked next?

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Kpi:
    name: str
    value: str
    status: str
    note: str


def build_support_kpis(tickets: pd.DataFrame) -> list[Kpi]:
    required = {"ticket_id", "team", "status", "reply_hours", "satisfaction"}
    missing = required.difference(tickets.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    clean = tickets.copy()
    clean["reply_hours"] = pd.to_numeric(clean["reply_hours"], errors="coerce")
    clean["satisfaction"] = pd.to_numeric(clean["satisfaction"], errors="coerce")

    if clean[["reply_hours", "satisfaction"]].isna().any().any():
        raise ValueError("Dashboard metrics need numeric reply_hours and satisfaction values.")

    open_share = clean["status"].eq("open").mean()
    average_reply = clean["reply_hours"].mean()
    average_satisfaction = clean["satisfaction"].mean()

    return [
        Kpi("Open ticket share", f"{open_share:.0%}", "watch" if open_share > 0.35 else "ok", "High share means queues may be building."),
        Kpi("Average reply hours", f"{average_reply:.1f}", "watch" if average_reply > 4 else "ok", "Slow replies affect customer trust."),
        Kpi("Average satisfaction", f"{average_satisfaction:.1f}/5", "watch" if average_satisfaction < 4 else "ok", "Low scores need qualitative review."),
    ]


sample = pd.DataFrame(
    [
        {"ticket_id": "T-1", "team": "Billing", "status": "closed", "reply_hours": "2.5", "satisfaction": "4.7"},
        {"ticket_id": "T-2", "team": "Support", "status": "open", "reply_hours": "5.0", "satisfaction": "3.8"},
        {"ticket_id": "T-3", "team": "Support", "status": "closed", "reply_hours": "3.0", "satisfaction": "4.3"},
    ]
)

for kpi in build_support_kpis(sample):
    print(f"{kpi.name}: {kpi.value} [{kpi.status}]")
```

This example keeps the calculation small, but it models serious habits: required columns, numeric conversion, named KPI objects, and status labels that help a reader interpret the numbers.

## ⚠️ Common Mistakes

- Starting with chart type before defining the decision.
- Showing every available column instead of a few meaningful signals.
- Treating a high total as useful without scale or context.
- Publishing stale metrics without a freshness note.
- Forgetting that small groups may reveal private behavior.

## 💡 Reminder

Every KPI should earn its place by helping someone decide, investigate, or stop a risky action.

## 🧼 Clean-Code Lens

- Keep metric calculation separate from rendering.
- Use named data structures for KPI values and notes.
- Validate dashboard inputs before computing percentages.
- Store thresholds near the metric they explain.
- Avoid hidden global state so the dashboard can be tested.

## 🧪 Practice Tasks

1. Add a KPI for the share of urgent tickets.
2. Change the thresholds and explain why your audience needs different boundaries.
3. Add a freshness note such as `Data through 2026-04-30`.
4. Split `build_support_kpis` into validation and calculation functions.
5. Write a short dashboard audience statement for a support manager.

## ✅ Knowledge Check

1. Why is a dashboard called a decision surface?
2. What is the difference between a KPI and a raw column?
3. Why does the code validate required columns first?
4. Why can a high total be misleading without context?
5. What should happen when a dashboard metric uses stale data?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: audience, action, raw data versus decision signal, input contract, freshness
  WATCH: totals can hide scale, missing values, and changing row counts
END

PRACTICE
BEGIN
  ADD: urgent share, threshold constants, freshness field
  REFACTOR: validate inputs before metric calculation
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [pandas user guide: Essential basic functionality](https://pandas.pydata.org/pandas-docs/stable/user_guide/basics.html)
- [pandas user guide: Group by split-apply-combine](https://pandas.pydata.org/pandas-docs/stable/user_guide/groupby.html)

## 🧭 Takeaways

- A useful dashboard starts with an audience and decision.
- KPI code should validate inputs before trusting the numbers.
- Status labels and notes help readers understand what needs attention.
