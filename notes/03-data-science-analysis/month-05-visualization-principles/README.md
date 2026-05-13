# Month 05: Visualization Principles

## 🎯 Month Goal

By the end of this month, learners can turn cleaned analysis data into honest, readable charts that support a clear narrative. They will choose chart types based on the question, label uncertainty and caveats, protect private data, and package a small set of visuals for a portfolio-ready analysis brief.

## Required Prior Knowledge

- Core Python functions, dictionaries, files, exceptions, and tests.
- Data Science Month 01 CSV literacy, profiling, and privacy boundaries.
- Data Science Month 02 pandas inspection, filtering, derived columns, and grouped summaries.
- Data Science Month 03 cleaning decisions, missing-data handling, and audit trails.
- Data Science Month 04 joins, reshaping, grouping, and defensible business metrics.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Chart purpose and chart selection | Match a business question to an honest visual form. |
| 2 | Categorical and time-based charts | Build labeled bar and line charts from grouped data. |
| 3 | Distribution and comparison charts | Show spread, skew, outliers, and segment differences. |
| 4 | Narrative chart packs | Produce a privacy-aware chart pack with tests and caveats. |

## 📚 Lessons

1. `01-visual-questions-and-chart-selection.md`
2. `02-categorical-comparisons-with-bar-charts.md`
3. `03-time-trends-with-line-charts.md`
4. `04-distributions-histograms-and-box-plots.md`
5. `05-color-annotation-accessibility-and-privacy.md`
6. `06-chart-pack-with-narrative-capstone.md`

## 🧪 Capstone

Build a **chart pack with narrative** from small synthetic sales and support data. The capstone should:

- Load controlled in-memory data with pandas.
- Validate required columns before plotting.
- Build at least three charts: categorical comparison, time trend, and distribution or service-quality view.
- Save figures to a controlled output folder.
- Produce a short narrative summary with caveats.
- Avoid exposing customer names, emails, ticket text, or rare private segments.
- Include chart metadata that explains source data, filters, metric definitions, and known limitations.
- Run a small `unittest` suite against validation and chart-pack output.

## 🧼 Quality Gates

- Learner can explain what question each chart answers.
- Learner chooses bar, line, histogram, box plot, or scatter based on data shape.
- Learner labels axes, units, time windows, and filters.
- Learner avoids misleading scales, cherry-picked windows, and decorative color.
- Learner protects private identifiers and warns about small groups.
- Learner can rerun the chart pack and get the same files and narrative from the same input.

## 🔗 Core References

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [pandas documentation](https://pandas.pydata.org/pandas-docs/stable/)
- [pandas User Guide: Chart visualization](https://pandas.pydata.org/docs/user_guide/visualization.html)
- [pandas API reference: `DataFrame.plot`](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.plot.html)
- [Matplotlib quick start guide](https://matplotlib.org/stable/users/explain/quick_start.html)
- [Matplotlib pyplot tutorial](https://matplotlib.org/stable/tutorials/pyplot.html)
