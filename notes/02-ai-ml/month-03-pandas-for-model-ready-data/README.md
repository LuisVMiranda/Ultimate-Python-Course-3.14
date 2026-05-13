# Month 03: pandas For Model-Ready Data

## 🎯 Month Goal

By the end of this month, learners can use pandas to load, inspect, clean, combine, and export tabular data for AI/ML experiments without hiding data-quality problems or leaking validation information into training decisions.

## Required Prior Knowledge

- Core Python functions, dictionaries, files, exceptions, and `pathlib`.
- AI/ML Month 01 concepts: datasets, labels, leakage, privacy, and baseline thinking.
- AI/ML Month 02 concepts: NumPy arrays, shape, dtype, masks, vectorized operations, and training-only transformations.
- Basic comfort reading CSV-style tabular data.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | DataFrame mental models and CSV contracts | Load tables and check schema assumptions before cleaning. |
| 2 | Missing data, dtypes, text cleanup, and validation | Make explicit cleaning decisions that preserve meaning. |
| 3 | Filtering, grouping, joining, and leakage boundaries | Build useful views without mixing future or target information. |
| 4 | Feature tables, splits, reproducible exports, and capstone | Produce a clean training dataset package for later modeling. |

## 📚 Lessons

1. `01-dataframes-as-inspectable-datasets.md`
2. `02-loading-csvs-and-defining-a-data-contract.md`
3. `03-missing-values-types-and-cleaning-decisions.md`
4. `04-filtering-grouping-and-joining-without-leakage.md`
5. `05-feature-tables-splits-and-reproducible-exports.md`
6. `06-clean-training-dataset-capstone.md`

## 🧪 Capstone

Build a **clean training dataset package** for a small customer-support churn or escalation prediction project. The project should:

- Load raw CSV rows with pandas.
- Validate required columns and expected dtypes.
- Normalize text categories without exposing private identifiers.
- Decide how to handle missing values and document each choice.
- Join safe lookup tables without creating many-to-many row explosions.
- Split rows before fitting any learned cleaning or imputation values.
- Export clean training and validation CSV files plus a JSON metadata report.
- Explain privacy, leakage, and reproducibility risks in plain English.

## 🧼 Quality Gates

- Learner can explain a DataFrame as a labeled table with rows, columns, index, and dtype information.
- Learner can inspect raw data before changing it.
- Learner can define a lightweight data contract for required columns.
- Learner can distinguish missingness that should be filled from missingness that should be investigated.
- Learner can use joins and grouped summaries without leaking target or future information.
- Learner can produce reproducible exports with metadata that another developer can review.

## 🔗 Core References

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [pandas documentation](https://pandas.pydata.org/docs/)
- [pandas User Guide](https://pandas.pydata.org/docs/user_guide/)
- [pandas IO tools](https://pandas.pydata.org/docs/user_guide/io.html)
- [pandas working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)

