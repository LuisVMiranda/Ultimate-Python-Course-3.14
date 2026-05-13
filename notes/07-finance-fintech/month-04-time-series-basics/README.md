# Month 04: Time Series Basics

## 🎯 Month Goal

By the end of this month, you will be able to turn fictional expense records into month-by-month summaries, compare periods honestly, compute simple trend signals, and produce a privacy-aware expense trend report with deterministic tests.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Time-series mental models | Explain why dates, period boundaries, and missing months matter in finance reports. |
| 2 | Grouping and summarizing | Convert dated expense rows into monthly totals by category with exact money values. |
| 3 | Trends and interpretation limits | Compare periods, calculate simple moving averages, and avoid advice-like claims. |
| 4 | Expense trend report capstone | Ship a local, fictional-data trend reporter CLI with tests and a minimized JSON report. |

## Lessons

1. `01-time-series-mental-models-and-date-boundaries.md`
2. `02-grouping-expenses-by-month-and-category.md`
3. `03-period-comparisons-and-change-rates.md`
4. `04-moving-averages-and-trend-signals.md`
5. `05-privacy-aware-trend-reports-and-tests.md`
6. `06-expense-trend-report-capstone.md`

## Capstone

Build an expense trend reporter that reads fictional local CSV expenses, validates dates and money values, groups spending by month and category, fills missing months, computes simple trend signals, writes a privacy-aware JSON report, and includes deterministic tests for parsing, grouping, trend calculation, and report output.

## Quality Gates

- Learner can explain why a financial time series needs clear date boundaries.
- Learner can group fictional expenses by month without using floating-point money math.
- Learner can identify missing periods instead of silently skipping them.
- Learner can describe trends as report observations, not personal financial advice.
- Learner can test period grouping and report generation with deterministic fixtures.
