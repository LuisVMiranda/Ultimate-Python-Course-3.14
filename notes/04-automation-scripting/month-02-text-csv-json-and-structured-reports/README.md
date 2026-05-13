# Month 02: Text, CSV, JSON, and Structured Reports

## 🎯 Month Goal

By the end of this month, learners should be able to read messy text and CSV exports, validate rows, clean values, write JSON evidence, and produce a structured report that another person can review.

The month builds toward a **CSV cleanup reporter**. It continues the Month 01 safety mindset: inspect first, keep raw inputs unchanged, write cleaned outputs to a separate folder, and record what changed.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Text normalization and small parsing rules | Clean whitespace, casing, and simple labels without destroying meaning. |
| 2 | CSV reading, headers, and row validation | Load tabular exports safely and report invalid rows. |
| 3 | JSON manifests and structured evidence | Store machine-readable cleanup summaries. |
| 4 | Report writing, tests, and capstone | Build a tested CSV cleanup reporter with cleaned CSV and JSON report outputs. |

## 📚 Lessons

1. `01-text-cleanup-and-normalization.md`
2. `02-reading-csv-files-and-validating-rows.md`
3. `03-writing-clean-csv-outputs.md`
4. `04-json-manifests-and-run-metadata.md`
5. `05-structured-report-generation-and-review.md`
6. `06-csv-cleanup-reporter-capstone.md`

## 🧪 Capstone

Build a **CSV cleanup reporter** that can:

- Read a customer-style CSV export.
- Validate required headers.
- Clean names, email addresses, status values, and numeric totals.
- Skip invalid rows without changing the raw input file.
- Write a cleaned CSV to an output folder.
- Write a JSON report with counts, warnings, and source metadata.
- Test parsing, validation, cleaning, output writing, and report generation.

## 🧼 Quality Gates

- The learner can explain why raw input files should remain unchanged.
- The learner can open CSV files with `newline=""` and explicit `encoding`.
- The learner can separate parsing, validation, cleaning, reporting, and file writing.
- The learner can use JSON for machine-readable evidence.
- The learner can avoid leaking private raw values in public reports.
- The learner can test cleanup behavior with a disposable workspace.

## 🔗 Core References

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 text sequence type documentation](https://docs.python.org/3.14/library/stdtypes.html#text-sequence-type-str)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

