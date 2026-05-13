# Month 03: CSV Imports And Reconciliation

## 🎯 Month Goal

By the end of this month, you will be able to import fictional bank-statement CSV files, validate money and date fields, detect duplicate rows, match statement activity against an internal ledger, and produce a privacy-aware reconciliation report with deterministic tests.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Statement CSV boundaries | Explain what can go wrong when financial rows arrive from spreadsheets or exports. |
| 2 | Parsing and validation | Convert CSV text into typed records with `Decimal`, dates, required headers, and clear errors. |
| 3 | Matching and reconciliation | Compare ledger records to statement lines without hiding duplicates or mismatches. |
| 4 | Bank statement matcher capstone | Ship a local, fictional-data matcher CLI with tests and a privacy-aware report. |

## Lessons

1. `01-statement-csv-imports-and-safety-boundaries.md`
2. `02-parsing-dates-money-and-required-columns.md`
3. `03-normalization-duplicates-and-import-audit-trails.md`
4. `04-matching-ledger-transactions-to-statement-lines.md`
5. `05-reconciliation-reports-privacy-and-tests.md`
6. `06-bank-statement-matcher-capstone.md`

## Capstone

Build a bank statement matcher that reads fictional ledger and statement CSV files, validates rows, finds exact and suspicious matches, reports unmatched records, protects private descriptions, and includes deterministic tests for parsing, duplicate detection, matching, and report output.

## Quality Gates

- Learner can explain why CSV imports need schema checks before reconciliation.
- Learner can parse dates and money-like values without binary floating-point math.
- Learner can identify duplicate statement rows using stable fields.
- Learner can separate exact matches, unmatched ledger records, unmatched statement rows, and review-needed candidates.
- Learner can produce a report that is useful for audit review without exposing unnecessary financial detail.
