# Month 11: Testing Financial Calculations

## 🎯 Month Goal

By the end of this month, learners can design deterministic tests for money-like calculations, ledger invariants, reconciliation edge cases, privacy-safe fixtures, and regression risks. The goal is not to prove that a financial system is legally certified or investment-ready. The goal is to build test habits that make financial mistakes easier to catch before they reach people.

This month treats tests as product protection. A budget report, reconciliation script, portfolio summary, fraud review queue, or audit report is only useful if its calculations can be checked, repeated, and explained.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Money invariants and expected results | Learner can turn finance rules into testable examples. |
| 2 | Edge cases and rounding boundaries | Learner can test `Decimal` calculations without float drift. |
| 3 | Fixtures, regression tests, and mocks | Learner can isolate local data, time, and provider-like inputs. |
| 4 | Test-suite capstone | Learner can build a finance test suite with readable failure messages. |

## Lessons

1. `01-test-thinking-for-money-systems.md`
2. `02-decimal-assertions-rounding-and-tolerances.md`
3. `03-ledger-invariants-and-reconciliation-edge-cases.md`
4. `04-fixtures-mocks-and-deterministic-time.md`
5. `05-privacy-safe-test-data-and-regression-coverage.md`
6. `06-finance-test-suite-capstone.md`

## Capstone

Build a local finance test suite for fictional ledger, reconciliation, and report calculations. The suite uses `unittest`, `Decimal`, local fixtures, deterministic dates, privacy-safe sample data, and clear failure messages.

## Quality Gates

- Learner can explain why financial tests must check business invariants, not only lines of code.
- Learner can compare exact `Decimal` assertions, quantized values, and tolerance-like checks for derived metrics.
- Learner can test ledger balance, duplicate detection, reconciliation gaps, and report totals.
- Learner can isolate filesystem, time, and provider-like data with local deterministic fixtures.
- Learner can create privacy-safe test data that preserves shape without exposing real accounts or transactions.
- Learner can frame test results as engineering confidence, not financial advice, legal certification, or regulatory approval.
