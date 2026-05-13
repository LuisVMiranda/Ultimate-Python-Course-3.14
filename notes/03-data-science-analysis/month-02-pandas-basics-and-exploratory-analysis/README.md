# Month 02: pandas Basics And Exploratory Analysis

## 🎯 Month Goal

By the end of this month, learners can load a small business dataset with pandas, inspect its structure, select and filter rows safely, create clear derived columns, compute grouped summaries, document limitations, and prepare a sales summary notebook-style report that is honest, repeatable, and privacy-aware.

## Required Prior Knowledge

- Core Python functions, dictionaries, files, exceptions, and tests.
- Data Science Month 01 table literacy, CSV safety, type conversion, missing values, privacy flags, and profile reports.
- Basic arithmetic, percentages, and the habit of asking what one row represents.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | pandas mental model, `DataFrame`, `Series`, and CSV loading | Explain pandas objects and inspect imported data without overclaiming. |
| 2 | Schema checks, types, selection, filtering, and assignment | Cleanly prepare analysis columns while avoiding accidental mutation. |
| 3 | Exploratory summaries, grouping, and business questions | Produce defensible totals, averages, counts, and segment comparisons. |
| 4 | Notebook-style reporting and capstone | Build a sales summary analysis that separates evidence from interpretation. |

## 📚 Lessons

1. `01-pandas-dataframes-series-and-first-inspection.md`
2. `02-loading-csvs-and-checking-analysis-schema.md`
3. `03-selecting-filtering-and-creating-columns.md`
4. `04-exploratory-summaries-and-data-quality-checks.md`
5. `05-grouping-aggregation-and-business-questions.md`
6. `06-sales-summary-notebook-capstone.md`

## 🧪 Capstone

Build a **sales summary notebook-style report** from a small synthetic CSV export. The report should:

- Load sales rows with pandas.
- Validate required columns.
- Convert dates and money-like values intentionally.
- Keep private customer identifiers out of published summaries.
- Compute revenue, order counts, average order value, return rate, and regional totals.
- Include data-quality warnings and analysis limitations.
- Export a clean summary table that can be checked outside the notebook.
- Include small tests or assertions for the transformation logic.

## 🧼 Quality Gates

- Learner can explain `DataFrame`, `Series`, index, column, dtype, mask, grouping, and aggregation in plain language.
- Learner validates expected columns before analysis.
- Learner uses `.loc`, `.assign`, and named helper functions instead of tangled notebook cells.
- Learner distinguishes data inspection from business interpretation.
- Learner avoids publishing raw private rows or customer identifiers.
- Learner can explain why pandas is useful without treating it as magic.

## 🔗 Core References

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [pandas documentation](https://pandas.pydata.org/pandas-docs/stable/)
- [pandas User Guide](https://pandas.pydata.org/docs/user_guide/)
- [pandas `read_csv` API reference](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.read_csv.html)

