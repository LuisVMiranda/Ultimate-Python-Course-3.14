# Month 02: Ledgers And Transactions

## 🎯 Month Goal

By the end of this month, you will be able to model a small personal ledger with clear transaction signs, reliable `Decimal` money values, auditable records, privacy-aware exports, and a command-line workflow that can add, list, summarize, and validate fictional transactions.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Ledger mental models and transaction signs | Explain why every transaction needs direction, date, category, and traceability. |
| 2 | Data models and validation | Build transaction records that reject ambiguous or unsafe money data. |
| 3 | Balances, summaries, and audit trails | Calculate totals while preserving a readable trail of how each number was produced. |
| 4 | Personal ledger CLI capstone | Ship a local, fictional-data ledger tool with tests and privacy-aware output. |

## Lessons

1. `01-ledger-mental-models-and-transaction-signs.md`
2. `02-transaction-data-models-and-validation.md`
3. `03-balances-categories-and-running-totals.md`
4. `04-json-storage-imports-and-audit-trails.md`
5. `05-ledger-reports-privacy-and-tests.md`
6. `06-personal-ledger-cli-capstone.md`

## Capstone

Build a personal ledger CLI that reads and writes fictional local JSON, validates transaction signs, calculates balances with `Decimal`, produces privacy-aware reports, and includes deterministic tests for money parsing, transaction validation, summaries, and CLI behavior.

## Quality Gates

- Learner can explain the difference between income, expense, transfer, and correction records.
- Learner can parse money from strings into `Decimal` without using binary floating-point values.
- Learner can preserve transaction IDs, dates, descriptions, categories, and source notes for auditability.
- Learner can produce useful summaries without exposing unnecessary private detail.
- Learner can test ledger invariants with small deterministic fixtures.
