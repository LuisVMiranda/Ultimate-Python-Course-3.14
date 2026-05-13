# Month 01: Data Literacy, Files, Rows, Columns, And Types

## 🎯 Month Goal

By the end of this month, learners can open a small CSV dataset safely, explain rows and columns in plain language, identify basic data types, detect missing and suspicious values, compute simple summaries, and produce a CSV profile report that is honest about limitations.

## Required Prior Knowledge

- Core Python functions, lists, dictionaries, files, exceptions, and basic tests.
- Basic comfort with percentages and averages.
- Willingness to inspect data before trusting it.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Data literacy, rows, columns, and files | Explain what a dataset contains and where risk enters. |
| 2 | Reading CSV files and validating headers | Load rows with `csv.DictReader` and reject unclear structure. |
| 3 | Data types, missing values, and summaries | Convert values intentionally and compute simple column profiles. |
| 4 | Reporting, limitations, and capstone | Save a readable JSON profile report for a small CSV file. |

## 📚 Lessons

1. `01-data-literacy-and-table-thinking.md`
2. `02-reading-csv-files-safely.md`
3. `03-columns-types-and-conversion-boundaries.md`
4. `04-missing-values-counts-and-simple-summaries.md`
5. `05-data-quality-privacy-and-analysis-limits.md`
6. `06-csv-profile-report-capstone.md`

## 🧪 Capstone

Build a **CSV profile report** for a small business dataset. The report should:

- Load a CSV file with clear headers.
- Count rows and columns.
- Record detected column types.
- Count missing values.
- Summarize numeric columns.
- Count repeated categories.
- Flag privacy-sensitive column names.
- Save a readable JSON report.
- State what the report does not prove.

## 🧼 Quality Gates

- Learner can explain row, column, header, value, type, missing value, summary, and profile report in plain language.
- Learner opens CSV files with `newline=""` and `csv.DictReader`.
- Learner converts text to numbers only at explicit boundaries.
- Learner separates loading, profiling, and report writing.
- Learner can explain why a summary is not automatically a conclusion.
- Learner avoids exposing private data in reports.

## 🔗 Core References

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `collections` documentation](https://docs.python.org/3.14/library/collections.html)
