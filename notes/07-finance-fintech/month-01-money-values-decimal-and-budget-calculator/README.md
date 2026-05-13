# Month 01: Money Values, Decimal, and Budget Calculator

## 🎯 Month Goal

By the end of this month, learners can build a small **budget calculator** that handles money-like values with `Decimal`, applies an explicit rounding policy, validates budget categories, protects private details, and produces reviewable summaries from fictional local data.

This month is not personal financial advice. It teaches the engineering habits behind finance software: exact decimal input, predictable rounding, clear categories, testable calculations, and careful reporting.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Money mental models and finance safety | Explain why finance code needs precision, auditability, and privacy. |
| 2 | `Decimal`, quantization, and rounding policy | Convert text amounts safely and round to cents intentionally. |
| 3 | Income, expenses, categories, and validation | Model a simple budget without mixing input/output and calculations. |
| 4 | Reports, tests, and capstone | Build a tested budget calculator with safe local fixtures. |

## 📚 Lessons

1. `01-money-mental-models-and-finance-safety.md`
2. `02-decimal-values-and-exact-money-input.md`
3. `03-rounding-policy-and-budget-percentages.md`
4. `04-budget-lines-categories-and-validation.md`
5. `05-privacy-aware-budget-reports-and-tests.md`
6. `06-budget-calculator-capstone.md`

## 🧪 Capstone

Build a **budget calculator** command-line tool that can:

- Read fictional income and expense entries from a local JSON fixture.
- Convert money values from strings to `Decimal`.
- Reject malformed, negative, or unsupported amounts.
- Classify spending into allowed budget categories.
- Apply an explicit cents-rounding policy.
- Summarize income, expenses, remaining money, and category percentages.
- Produce JSON and Markdown reports without exposing names, account numbers, or bank details.
- Include `unittest` coverage for parsing, rounding, totals, validation, and report output.

## 🧼 Quality Gates

- Learner can explain why `float` is a poor default for money-like values.
- Learner can build `Decimal` values from strings and round with `quantize()`.
- Learner can state the rounding policy used by a calculation.
- Learner can separate financial calculation logic from file reading and printing.
- Learner can avoid storing or printing unnecessary financial personal data.
- Learner can test financial edge cases with deterministic fixtures.

## 🔗 Core References

- [Python 3.14 `decimal`](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Consumer Financial Protection Bureau: Learning about budgets](https://www.consumerfinance.gov/consumer-tools/educator-tools/youth-financial-education/teach/activities/learning-about-budgets/)

