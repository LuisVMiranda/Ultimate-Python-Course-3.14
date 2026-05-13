# Month 03: Cleaning, Missing Data, And Outliers

## 🎯 Month Goal

By the end of this month, learners can turn a messy survey export into a documented clean dataset. They will inspect raw rows, standardize columns and categories, make explicit missing-data decisions, flag outliers without blindly deleting them, run quality checks, and export a clean survey dataset with a short data-cleaning report.

## Required Prior Knowledge

- Core Python functions, dictionaries, files, exceptions, and tests.
- Data Science Month 01 CSV literacy, type conversion, missing values, and profile reports.
- Data Science Month 02 pandas loading, inspection, selection, assignment, summaries, and grouped analysis.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Cleaning mindset, audit trails, and raw-versus-clean boundaries | Explain why cleaning is decision-making, not cosmetic formatting. |
| 2 | Column names, types, categories, duplicates, and text normalization | Produce a predictable survey table shape without hiding raw evidence. |
| 3 | Missing-data decisions and outlier review | Choose drop, fill, keep, or flag based on the question and risk. |
| 4 | Quality checks, exports, and capstone report | Build a clean survey dataset plus a transparent cleaning log. |

## 📚 Lessons

1. `01-data-cleaning-mental-models-and-audit-trails.md`
2. `02-standardizing-columns-types-and-categories.md`
3. `03-missing-data-decisions-and-imputation.md`
4. `04-detecting-outliers-with-context.md`
5. `05-cleaning-pipelines-quality-checks-and-exports.md`
6. `06-clean-survey-dataset-capstone.md`

## 🧪 Capstone

Build a **clean survey dataset** from a small synthetic customer-satisfaction export. The capstone should:

- Load raw survey rows with pandas.
- Preserve raw data separately from cleaned output.
- Standardize column names and category labels.
- Parse dates, numbers, booleans, and rating fields intentionally.
- Detect duplicate response IDs.
- Flag suspicious duration and rating values.
- Apply missing-data rules that are documented in a cleaning log.
- Export a clean public dataset without private email fields.
- Run small tests for validation, cleaning, and report behavior.

## 🧼 Quality Gates

- Learner can explain the difference between raw data, cleaned data, and analysis-ready data.
- Learner records cleaning decisions instead of silently changing values.
- Learner uses `isna()`, `notna()`, `dropna()`, and `fillna()` intentionally.
- Learner treats outliers as investigation prompts before deletion.
- Learner avoids publishing private survey identifiers or raw free-text fields.
- Learner can rerun the same cleaning function and get the same result.

## 🔗 Core References

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [pandas documentation](https://pandas.pydata.org/pandas-docs/stable/)
- [pandas User Guide: Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)
- [pandas API reference: `DataFrame.dropna`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.dropna.html)
- [pandas API reference: `DataFrame.fillna`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.fillna.html)
- [pandas API reference: `DataFrame.drop_duplicates`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.drop_duplicates.html)
