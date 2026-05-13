# Month 06: Statistics Foundations

## 🎯 Month Goal

By the end of this month, learners can explain basic statistical summaries, uncertainty, sampling risk, and A/B test results in plain English. They will calculate defensible metrics, avoid overclaiming from small or biased data, and build a short A/B result explanation that includes caveats, privacy boundaries, and checks.

## Required Prior Knowledge

- Core Python functions, files, dictionaries, exceptions, and `unittest`.
- Data Science Month 01 data literacy, CSV profiling, and privacy boundaries.
- Data Science Month 02 pandas inspection and exploratory summaries.
- Data Science Month 03 cleaning decisions, missing-data flags, and audit trails.
- Data Science Month 04 grouping, reshaping, and business metrics.
- Data Science Month 05 chart selection, narrative caveats, and public-safe reporting.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Descriptive statistics and spread | Choose mean, median, range, standard deviation, and quantiles honestly. |
| 2 | Samples, populations, and bias | Explain why a dataset may not represent the people or process being discussed. |
| 3 | Uncertainty and comparison | Compute simple confidence intervals and compare groups without fake certainty. |
| 4 | A/B result explanation | Produce a tested, privacy-aware analysis note for an experiment result. |

## 📚 Lessons

1. `01-descriptive-statistics-and-question-fit.md`
2. `02-variation-spread-and-outliers.md`
3. `03-samples-populations-and-bias.md`
4. `04-confidence-intervals-and-uncertainty-language.md`
5. `05-ab-tests-effect-size-and-practical-significance.md`
6. `06-ab-result-explanation-capstone.md`

## 🧪 Capstone

Build an **A/B result explanation** for a synthetic onboarding experiment. The capstone should:

- Validate required columns and nonnegative counts.
- Calculate conversion rates, absolute lift, relative lift, pooled standard error, a confidence interval, and an approximate z-style p-value.
- Translate the numbers into careful business language.
- Warn when sample sizes are small, rates are extreme, or practical impact is weak.
- Avoid user-level identifiers and private event logs in public output.
- Include a small `unittest` suite for validation, math checks, and explanation wording.

## 🧼 Quality Gates

- Learner can explain the difference between descriptive statistics and causal claims.
- Learner can choose mean or median based on skew and outliers.
- Learner can describe spread using range, standard deviation, and quantiles.
- Learner can identify sampling bias and missing context.
- Learner can explain confidence intervals as uncertainty ranges, not guarantees.
- Learner can discuss A/B results with statistical and practical significance separated.

## 🔗 Core References

- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [Python 3.14 `math` documentation](https://docs.python.org/3.14/library/math.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [pandas documentation](https://pandas.pydata.org/pandas-docs/stable/)
- [pandas `DataFrame.groupby` documentation](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.groupby.html)
- [pandas essential basic functionality guide](https://pandas.pydata.org/pandas-docs/stable/user_guide/basics.html)
