# Month 06: Portfolio Metrics And Risk Basics

## 🎯 Month Goal

By the end of this month, you will be able to build a local portfolio summary tool that reads fictional holdings and period values, calculates allocation, returns, concentration, and simple risk signals, and writes a privacy-aware educational report without giving investment advice.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Portfolio mental models | Explain holdings, market value, allocation, and no-advice boundaries. |
| 2 | Returns and cash-flow context | Calculate simple period returns with explicit contribution handling. |
| 3 | Allocation and concentration | Detect overweight positions and asset-class concentration. |
| 4 | Risk summary capstone | Ship a deterministic portfolio summary tool with tests and minimized reports. |

## Lessons

1. `01-portfolio-mental-models-and-safety-boundaries.md`
2. `02-market-value-allocation-and-weights.md`
3. `03-period-returns-cash-flows-and-benchmarks.md`
4. `04-risk-signals-volatility-and-drawdown.md`
5. `05-privacy-aware-portfolio-reports-and-tests.md`
6. `06-portfolio-summary-tool-capstone.md`

## Capstone

Build a portfolio summary CLI that reads fictional local JSON files, validates holdings and period values, calculates market value, allocation weights, contribution-adjusted returns, simple volatility and drawdown signals, flags concentration risks, and writes a bounded report that clearly states educational limits.

## Quality Gates

- Learner can explain that metrics summarize a portfolio; they do not recommend trades.
- Learner can calculate market values and allocation weights with `Decimal`.
- Learner can separate portfolio performance from deposits and withdrawals.
- Learner can identify concentration and drawdown signals without overstating certainty.
- Learner can test financial calculations with deterministic fictional fixtures.
