# Month 08: Reproducible Notebooks And Scripts

## 🎯 Month Goal

By the end of this month, learners can turn an analysis into a repeatable workflow: a clean notebook for exploration, a script for reruns, configuration for different inputs, report artifacts with metadata, and tests that prove the output can be rebuilt.

## Required Prior Knowledge

- Core Python functions, files, exceptions, dataclasses, `argparse`, `json`, `hashlib`, and `unittest`.
- Data Science Month 01 CSV literacy and privacy boundaries.
- Data Science Month 02 pandas inspection and grouping.
- Data Science Month 05 chart/report honesty.
- Data Science Month 07 safe file and database thinking.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Reproducibility mental models and notebook discipline | Explain why rerunnable analysis matters. |
| 2 | Scripts, entry points, and configuration | Run the same analysis without manual notebook clicks. |
| 3 | Safe paths, artifacts, metadata, and checks | Build reports that leave evidence of inputs and assumptions. |
| 4 | Capstone pipeline | Produce and test a repeatable report pipeline. |

## 📚 Lessons

1. `01-reproducibility-and-analysis-contracts.md`
2. `02-notebook-discipline-and-executable-cells.md`
3. `03-scripts-as-repeatable-analysis-entry-points.md`
4. `04-parameters-configuration-and-safe-paths.md`
5. `05-report-artifacts-metadata-and-rerun-checks.md`
6. `06-repeatable-report-pipeline-capstone.md`

## 🧪 Capstone

Build a **repeatable report pipeline** for a synthetic support dataset. The capstone should:

- Read a CSV from a controlled input folder.
- Validate required columns and row-level assumptions.
- Generate aggregate support metrics with pandas.
- Write a Markdown report and a JSON metadata file.
- Record input hashes, row counts, generated file names, and warnings.
- Include `unittest` coverage for successful runs, missing columns, safe paths, and report privacy.

## 🧼 Quality Gates

- Learner can explain reproducibility in plain English.
- Learner can separate exploration notebooks from rerunnable scripts.
- Learner can use `argparse` and configuration without hard-coded private paths.
- Learner can validate paths before reading or writing files.
- Learner can create report artifacts with metadata and input fingerprints.
- Learner can rerun the pipeline and compare output evidence.

## 🔗 Core References

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [pandas IO tools documentation](https://pandas.pydata.org/pandas-docs/stable/user_guide/io.html)
- [Jupyter Notebook Format documentation](https://nbformat.readthedocs.io/en/v5.10.2/)
