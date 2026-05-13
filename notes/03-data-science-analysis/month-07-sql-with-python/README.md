# Month 07: SQL With Python

## 🎯 Month Goal

By the end of this month, learners can use Python with SQLite to store analysis data, ask SQL questions safely, validate query results, and produce a small database-backed analysis report. They will understand how tables, keys, joins, transactions, parameters, and aggregate queries fit into professional data work.

## Required Prior Knowledge

- Core Python functions, dictionaries, files, exceptions, context managers, and `unittest`.
- Data Science Month 01 CSV literacy, column types, and privacy boundaries.
- Data Science Month 02 pandas-style exploratory thinking.
- Data Science Month 03 cleaning decisions and audit trails.
- Data Science Month 04 joins, grouping, and reconciliation.
- Data Science Month 06 cautious statistical and business language.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Database mental models and SQLite | Create a small database, table, and first queries from Python. |
| 2 | SELECT, filters, parameters, and sorting | Ask business questions without unsafe string-built SQL. |
| 3 | CSV imports, validation, and transactions | Load file data into SQLite with clear checks and rollback behavior. |
| 4 | Joins, aggregates, and capstone reporting | Build a tested database-backed analysis report. |

## 📚 Lessons

1. `01-database-thinking-and-sqlite-foundations.md`
2. `02-select-filter-sort-and-aggregate-queries.md`
3. `03-safe-parameters-and-query-boundaries.md`
4. `04-loading-csv-data-into-sqlite.md`
5. `05-joining-tables-for-analysis.md`
6. `06-database-backed-analysis-capstone.md`

## 🧪 Capstone

Build a **database-backed analysis** for a synthetic customer support operation. The capstone should:

- Create an SQLite database with customer, ticket, and invoice-like tables.
- Insert synthetic data through parameterized statements.
- Validate required tables and expected result counts.
- Query joined support and revenue data with clear business questions.
- Produce aggregate, privacy-aware report lines rather than exposing raw customer records.
- Include a small `unittest` suite that checks schema creation, safe filters, join results, and public report wording.

## 🧼 Quality Gates

- Learner can explain tables, rows, columns, primary keys, and foreign keys in plain English.
- Learner can use `sqlite3.connect()` and close connections responsibly.
- Learner can use placeholders for values instead of string formatting.
- Learner can allowlist SQL identifiers when dynamic ordering or grouping is needed.
- Learner can import CSV rows with validation and transaction safety.
- Learner can join tables and compare row counts before trusting the output.
- Learner can produce aggregate, privacy-aware analysis results.

## 🔗 Core References

- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [SQLite documentation](https://www.sqlite.org/docs.html)
