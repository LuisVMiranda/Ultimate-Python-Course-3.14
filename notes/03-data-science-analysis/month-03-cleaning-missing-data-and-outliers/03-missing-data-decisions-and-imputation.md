# Missing Data Decisions And Imputation

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Detect missing values with pandas instead of equality checks.
- Compare keep, drop, fill, and flag decisions.
- Use imputation only when the rule is justified.
- Document missing-data decisions in a cleaning report.
- Avoid hiding private or biased data-quality problems.

## 🧠 Layman Explanation

Missing data is not just an empty box. It is a question: why is the box empty, and does that matter for this analysis? A blank age field may mean the respondent skipped the question. A blank satisfaction score may mean the survey was incomplete. Those are different problems.

Imputation means filling a missing value with a chosen substitute. It can be useful, but it can also make the data look more complete than it really is.

> Key mental model: filling a blank is a decision, not a fact.

## 🌍 Why This Matters

Hiring managers expect analysts to understand missingness. A report that fills every blank with zero can destroy trust. A report that deletes every incomplete row can bias the result toward people who answered every question. Professional cleaning keeps missingness visible enough for review.

## 📚 Concept Walkthrough

| Decision | Meaning | Use When |
|---|---|---|
| Keep missing | Leave as `NA` | Missingness is important evidence |
| Drop row | Remove incomplete record | Required field is missing for the analysis |
| Fill value | Replace with a chosen value | The replacement is defensible and documented |
| Add flag | Track that a value was missing | Downstream users need to know it was filled |
| Exclude column | Remove field from analysis | Missingness or privacy makes it unusable |

## 💻 Code Example

```python
from io import StringIO
from typing import Any

import pandas as pd


SURVEY = """response_id,age,satisfaction,department,would_recommend
R001,29,5,Support,true
R002,,4,Support,true
R003,35,,Billing,false
R004,44,3,,true
R005,,2,Billing,
"""


def prepare_missing_data(csv_text: str) -> tuple[pd.DataFrame, dict[str, Any]]:
    raw = pd.read_csv(StringIO(csv_text), dtype=str)
    prepared = raw.replace("", pd.NA).assign(
        age=lambda frame: pd.to_numeric(frame["age"], errors="coerce"),
        satisfaction=lambda frame: pd.to_numeric(frame["satisfaction"], errors="coerce"),
        department=lambda frame: frame["department"].fillna("Unknown"),
        would_recommend=lambda frame: frame["would_recommend"].map({"true": True, "false": False}),
    )

    missing_before = prepared.isna().sum().astype(int).to_dict()

    age_median = prepared["age"].median()
    cleaned = prepared.assign(
        age_was_missing=prepared["age"].isna(),
        age=prepared["age"].fillna(age_median),
    )

    analysis_ready = cleaned.dropna(subset=["satisfaction"]).copy()

    report = {
        "missing_before": missing_before,
        "age_fill_value": float(age_median),
        "rows_removed_missing_satisfaction": int(len(cleaned) - len(analysis_ready)),
        "decisions": [
            "Filled missing age with median and kept age_was_missing flag.",
            "Kept missing department as 'Unknown' because department is useful for grouping.",
            "Dropped rows missing satisfaction because satisfaction is the target analysis field.",
            "Left would_recommend missing when the respondent skipped the yes/no question.",
        ],
    }
    return analysis_ready, report


cleaned_survey, missing_report = prepare_missing_data(SURVEY)
print(cleaned_survey)
print(missing_report)
```

This example fills age because age helps grouping, but it keeps `age_was_missing` so reviewers know which ages were substitutes. It drops rows without satisfaction because the analysis is about satisfaction scores.

## 🧮 Missingness Review Table

| Field | Missing Risk | Possible Decision |
|---|---|---|
| `age` | Can bias demographic analysis | Fill with median and add missing flag |
| `satisfaction` | Required for score analysis | Drop from score analysis, count removal |
| `department` | Needed for grouping | Fill with `Unknown` and report count |
| `would_recommend` | Optional sentiment signal | Keep missing and avoid forced yes/no |

## ⚠️ Common Mistakes

- Checking missing values with `== None` or `== pd.NA`.
- Filling every numeric blank with zero.
- Dropping rows without reporting how many were removed.
- Forgetting that missingness may be correlated with dissatisfied users.
- Publishing a clean dataset without flags for imputed values.

## 💡 Reminder

Before filling a missing value, write the sentence you would tell a stakeholder: "We filled this because..."

## 🧼 Clean-Code Lens

- Count missing values before and after cleaning.
- Keep missing-data rules close to the fields they affect.
- Add boolean flags when filled values may influence interpretation.
- Return a report with row removals and fill values.
- Avoid in-place changes that make before/after review harder.

## 🧪 Practice Tasks

1. Add a `tenure_months` column with missing values and fill it with the median.
2. Add a `tenure_was_missing` flag.
3. Change the code to drop rows missing both `satisfaction` and `would_recommend`.
4. Add the final missing counts to the report.
5. Write a limitation sentence about median-filled age values.

## ✅ Knowledge Check

1. Why is `isna()` safer than comparing directly to `pd.NA`?
2. What is imputation?
3. Why does the example keep `age_was_missing`?
4. Why are rows missing satisfaction removed from this analysis?
5. What bias can appear if incomplete survey rows are dropped silently?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: to_numeric, median, fillna
END

TASK 2
BEGIN
  CONSIDER: isna before fill, boolean flag
END

TASK 3
BEGIN
  CONSIDER: dropna subset, how any or all changes behavior
END

TASK 4
BEGIN
  CONSIDER: cleaned.isna, sum, report dictionary
END

TASK 5
BEGIN
  CONSIDER: substitute value, distribution, interpretation limits
END
```

## 🔗 Resources

- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [pandas User Guide: Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)
- [pandas API reference: `DataFrame.fillna`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.fillna.html)
- [pandas API reference: `DataFrame.dropna`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.dropna.html)

## 🧭 Takeaways

- Missing data needs a decision, not a reflex.
- Imputed values should stay traceable.
- Dropped rows should be counted and explained.
- Missingness can affect fairness, privacy, and interpretation.
