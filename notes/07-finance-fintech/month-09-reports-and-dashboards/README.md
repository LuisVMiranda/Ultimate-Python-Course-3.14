# Month 09: Reports and Dashboards

## 🎯 Month Goal

By the end of this month, you will be able to build a monthly finance report tool that reads fictional local transaction data, validates money values with `Decimal`, groups results into clear metrics, writes minimized JSON and HTML reports, and presents dashboard-style signals without giving financial, tax, banking, or investment advice.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Report mental models | Separate raw records, metrics, summaries, and decisions. |
| 2 | Report schemas | Produce stable JSON-friendly report structures. |
| 3 | Dashboard presentation | Render text and HTML summaries with escaped data. |
| 4 | Testing and capstone | Ship a bounded CLI with deterministic fixtures and privacy checks. |

## Lessons

1. `01-reporting-mental-models-and-monthly-boundaries.md`
2. `02-report-schemas-totals-and-category-breakdowns.md`
3. `03-text-and-html-dashboard-rendering.md`
4. `04-dashboard-signals-thresholds-and-no-advice-framing.md`
5. `05-testing-reports-privacy-and-edge-cases.md`
6. `06-monthly-finance-report-capstone.md`

## Capstone

Build a monthly finance report CLI that reads fictional local CSV transactions, validates required fields, calculates monthly totals and category breakdowns, writes a minimized JSON report, writes an escaped HTML dashboard, and includes deterministic tests for report math, privacy minimization, and malformed input.

## Quality Gates

- Learner can explain the difference between a record, metric, report, and dashboard.
- Learner can calculate money-like report values with `Decimal`, not `float`.
- Learner can keep report schemas stable and explicit.
- Learner can escape HTML output and minimize sensitive financial details.
- Learner can test monthly report generation with deterministic local fixtures.
