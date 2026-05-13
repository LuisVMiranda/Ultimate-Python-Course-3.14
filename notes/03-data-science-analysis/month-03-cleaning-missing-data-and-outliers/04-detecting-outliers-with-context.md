# Detecting Outliers With Context

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why outliers need context before deletion.
- Use simple quantile-based rules to flag unusual survey values.
- Separate impossible values from unusual but possible values.
- Add outlier flags without destroying evidence.
- Report limitations around outlier handling.

## 🧠 Layman Explanation

An outlier is a value that stands far away from the rest. If most survey sessions last three minutes and one lasts eight hours, that value deserves attention. But unusual does not always mean wrong. A long session may be a browser tab left open, or it may be a real support interaction.

Outlier detection is a warning light, not a delete key.

> Key mental model: flag first, investigate second, remove only with a documented reason.

## 🌍 Why This Matters

Outliers can distort averages, hide data-entry problems, or reveal important edge cases. A professional analyst protects both accuracy and fairness by distinguishing impossible values, suspicious values, and rare but valid values.

## 📚 Concept Walkthrough

| Value Type | Example | Recommended Action |
|---|---|---|
| Impossible | Satisfaction score of 9 on a 1-5 survey | Fail validation or remove from scoring |
| Suspicious | Survey duration of 480 minutes | Flag for review |
| Rare but possible | Age of 92 | Keep if survey scope allows it |
| Influential | One very large purchase in a sales file | Report median and distribution, not only mean |

## 💻 Code Example

```python
from io import StringIO

import pandas as pd


SURVEY = """response_id,age,satisfaction,duration_minutes
R001,29,5,4
R002,41,4,5
R003,35,3,6
R004,67,2,18
R005,92,5,25
R006,34,1,480
"""


def flag_outliers(csv_text: str) -> tuple[pd.DataFrame, dict[str, float | int]]:
    survey = pd.read_csv(StringIO(csv_text))

    if not survey["satisfaction"].between(1, 5).all():
        raise ValueError("Satisfaction scores must be between 1 and 5")

    q1 = survey["duration_minutes"].quantile(0.25)
    q3 = survey["duration_minutes"].quantile(0.75)
    iqr = q3 - q1
    upper_fence = q3 + (1.5 * iqr)

    flagged = survey.assign(
        suspicious_duration=survey["duration_minutes"] > upper_fence,
        impossible_age=~survey["age"].between(13, 110),
    )

    report = {
        "duration_q1": float(q1),
        "duration_q3": float(q3),
        "duration_upper_fence": float(upper_fence),
        "suspicious_duration_count": int(flagged["suspicious_duration"].sum()),
        "impossible_age_count": int(flagged["impossible_age"].sum()),
    }
    return flagged, report


flagged_survey, outlier_report = flag_outliers(SURVEY)
print(flagged_survey)
print(outlier_report)
```

The interquartile range, or IQR, compares a value to the middle spread of the data. It is a useful beginner rule, but it is not a universal truth. The business question still matters.

## 📊 Outlier Decision Guide

| Question | Why It Matters | Safer Choice |
|---|---|---|
| Is the value impossible by survey rules? | Impossible values break analysis contracts | Exclude from metric and log count |
| Is it possible but unusual? | Rare values may be real | Flag and report with context |
| Does it control the average? | Mean can be pulled by extremes | Compare median and mean |
| Is it private or identifiable? | Extreme values can re-identify people | Aggregate or suppress small groups |

## ⚠️ Common Mistakes

- Deleting outliers because they make the chart look cleaner.
- Using one numeric rule without checking the survey scale.
- Forgetting that a 1-5 rating has built-in valid boundaries.
- Reporting only averages when extreme values affect the result.
- Publishing rows with extreme private details in examples or screenshots.

## 💡 Reminder

Outlier rules should create review columns. They should not erase the story before someone reads it.

## 🧼 Clean-Code Lens

- Use clearly named flags such as `suspicious_duration`.
- Keep validation rules for impossible values separate from review flags.
- Store thresholds in the report.
- Prefer median and count summaries when extremes exist.
- Avoid hiding raw private rows in public outputs.

## 🧪 Practice Tasks

1. Add a lower-fence check for unusually short survey durations.
2. Add a `rating_out_of_bounds` flag before raising an error.
3. Compare mean and median duration in the report.
4. Add a rule that suppresses row-level output for suspicious private cases.
5. Write a note explaining why age 92 might be kept but age 150 might not.

## ✅ Knowledge Check

1. What is an outlier?
2. Why should outliers be flagged before they are removed?
3. What does the IQR-based upper fence try to detect?
4. Why is a satisfaction score of 9 impossible in this survey?
5. How can outlier rows create privacy risk?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: q1, q3, iqr, lower fence
END

TASK 2
BEGIN
  CONSIDER: between 1 and 5, flag before validation decision
END

TASK 3
BEGIN
  CONSIDER: mean, median, extreme duration influence
END

TASK 4
BEGIN
  CONSIDER: aggregate report, no row-level private details
END

TASK 5
BEGIN
  CONSIDER: possible value, impossible value, survey scope
END
```

## 🔗 Resources

- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [pandas API reference: `Series.quantile`](https://pandas.pydata.org/docs/reference/api/pandas.Series.quantile.html)
- [pandas API reference: `Series.clip`](https://pandas.pydata.org/docs/reference/api/pandas.Series.clip.html)
- [pandas User Guide: Descriptive statistics](https://pandas.pydata.org/docs/user_guide/basics.html#descriptive-statistics)

## 🧭 Takeaways

- Outliers are investigation signals.
- Impossible values and unusual values need different handling.
- Thresholds belong in the cleaning report.
- Privacy review matters when rows are rare or extreme.
