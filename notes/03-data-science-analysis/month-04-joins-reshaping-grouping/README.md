# Month 04: Joins, Reshaping, And Grouping

## 🎯 Month Goal

By the end of this month, learners can combine related tables, reshape data for analysis, group rows into business metrics, and produce a small multi-table business report. They will learn to protect row counts, validate join assumptions, explain wide-versus-long data, and avoid publishing private identifiers.

## Required Prior Knowledge

- Core Python functions, files, dictionaries, exceptions, and tests.
- Data Science Month 01 CSV literacy, data contracts, privacy boundaries, and profile reports.
- Data Science Month 02 pandas loading, inspection, filtering, derived columns, and grouped summaries.
- Data Science Month 03 cleaning decisions, missing-data handling, audit trails, and safe exports.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Keys, relationships, and table cardinality | Explain how separate tables connect without guessing. |
| 2 | Safe joins, merge validation, and unmatched rows | Combine tables while checking row counts and missing matches. |
| 3 | Concatenation, wide/long reshaping, and pivot tables | Prepare data for repeated-month reports and business views. |
| 4 | Grouped metrics and capstone reporting | Build a reproducible multi-table report with quality notes. |

## 📚 Lessons

1. `01-joining-tables-with-keys-and-cardinality.md`
2. `02-safe-merge-validation-and-missing-matches.md`
3. `03-concat-stacking-and-monthly-files.md`
4. `04-reshaping-wide-long-and-pivot-tables.md`
5. `05-grouping-aggregation-and-business-metrics.md`
6. `06-multi-table-business-report-capstone.md`

## 🧪 Capstone

Build a **multi-table business report** from small synthetic order, customer, product, and return tables. The capstone should:

- Load separate tables from controlled in-memory CSV text.
- Validate required columns and uniqueness for dimension tables.
- Join orders to customers and products with `validate=`.
- Track unmatched rows before interpreting revenue.
- Reshape monthly sales from long data into a report-ready table.
- Group by region, category, and month.
- Exclude private customer names and emails from public output.
- Produce a dictionary-based report with metrics, warnings, and export-ready tables.
- Run a small `unittest` suite against join validation and aggregation behavior.

## 🧼 Quality Gates

- Learner can explain primary keys, foreign keys, and cardinality in plain language.
- Learner uses `merge(..., validate=...)` when the relationship has an expected shape.
- Learner checks unmatched rows instead of silently dropping them.
- Learner knows when to use `concat`, `melt`, `pivot`, `pivot_table`, and `groupby`.
- Learner separates raw identifiers from public metrics.
- Learner can rerun the report and get the same outputs from the same inputs.

## 🔗 Core References

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [pandas documentation](https://pandas.pydata.org/pandas-docs/stable/)
- [pandas User Guide: Merge, join, concatenate and compare](https://pandas.pydata.org/pandas-docs/stable/user_guide/merging.html)
- [pandas API reference: `merge`](https://pandas.pydata.org/docs/reference/api/pandas.merge.html)
- [pandas User Guide: Reshaping and pivot tables](https://pandas.pydata.org/pandas-docs/stable/user_guide/reshaping.html)
- [pandas User Guide: Group by: split-apply-combine](https://pandas.pydata.org/pandas-docs/stable/user_guide/groupby.html)
