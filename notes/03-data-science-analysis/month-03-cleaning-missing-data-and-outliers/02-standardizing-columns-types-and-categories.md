# Standardizing Columns, Types, And Categories

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Rename messy survey columns into predictable names.
- Convert text fields into dates, numbers, and categories intentionally.
- Normalize inconsistent category labels.
- Remove exact duplicate responses with a documented rule.
- Keep private columns out of cleaned public output.

## 🧠 Layman Explanation

A messy table is like a form where every person used a different spelling. One row says `support`, another says `Support`, and another says ` customer support `. A human understands they probably mean the same department, but pandas treats those as different strings until you standardize them.

Standardizing means choosing one clear format for columns, types, and category labels.

> Key mental model: clean data should make the same thing look the same way every time.

## 🌍 Why This Matters

In professional reporting, inconsistent labels create fake differences. A satisfaction report can show three departments when the company really has one support team spelled three ways. Type problems cause similar damage: numbers stored as text sort incorrectly, dates fail to compare, and missing values hide inside blank strings.

## 📚 Concept Walkthrough

| Cleaning Target | Messy Example | Clean Example |
|---|---|---|
| Column name | `Submitted At` | `submitted_at` |
| Number | `" 42 "` | integer-like numeric value |
| Date | `"04/01/2026"` | pandas datetime value |
| Category | `" customer support "` | `Support` |
| Duplicate row | Same response ID repeated | One retained row plus log note |

## 💻 Code Example

```python
from io import StringIO

import pandas as pd


RAW_SURVEY = """Response ID,Submitted At,Email Address,Age,Satisfaction,Department
R001,2026-04-01,a@example.com,29,5,Support
R002,2026-04-01,b@example.com, 41 ,4, customer support
R003,2026-04-02,c@example.com,35,3,BILLING
R003,2026-04-02,c@example.com,35,3,BILLING
"""


COLUMN_MAP = {
    "Response ID": "response_id",
    "Submitted At": "submitted_at",
    "Email Address": "email",
    "Age": "age",
    "Satisfaction": "satisfaction",
    "Department": "department",
}


DEPARTMENT_MAP = {
    "support": "Support",
    "customer support": "Support",
    "billing": "Billing",
}


def standardize_survey(csv_text: str) -> tuple[pd.DataFrame, list[str]]:
    raw = pd.read_csv(StringIO(csv_text), dtype=str)
    renamed = raw.rename(columns=COLUMN_MAP)
    missing = set(COLUMN_MAP.values()).difference(renamed.columns)
    if missing:
        raise ValueError(f"Missing standardized columns: {sorted(missing)}")

    cleaned = renamed.assign(
        response_id=renamed["response_id"].str.strip(),
        submitted_at=pd.to_datetime(renamed["submitted_at"], format="%Y-%m-%d", errors="raise"),
        age=pd.to_numeric(renamed["age"].str.strip(), errors="raise"),
        satisfaction=pd.to_numeric(renamed["satisfaction"], errors="raise"),
        department=(
            renamed["department"]
            .str.strip()
            .str.lower()
            .map(DEPARTMENT_MAP)
        ),
    )

    if cleaned["department"].isna().any():
        unknown = sorted(renamed.loc[cleaned["department"].isna(), "department"].unique())
        raise ValueError(f"Unknown department labels: {unknown}")

    duplicate_count = int(cleaned["response_id"].duplicated().sum())
    deduplicated = cleaned.drop_duplicates(subset=["response_id"], keep="first")

    public_columns = ["response_id", "submitted_at", "age", "satisfaction", "department"]
    log = [
        f"Renamed {len(COLUMN_MAP)} source columns.",
        f"Removed {duplicate_count} duplicate response IDs using keep='first'.",
        "Excluded email from public cleaned output.",
    ]
    return deduplicated.loc[:, public_columns].copy(), log


clean_survey, cleaning_log = standardize_survey(RAW_SURVEY)
print(clean_survey)
print(cleaning_log)
```

The duplicate rule is simple here: keep the first response for each `response_id`. In real work, you should confirm whether a later timestamp, completed status, or business rule is more appropriate.

## 🧾 Type And Category Checklist

| Check | pandas Tool | Question To Ask |
|---|---|---|
| Date parsing | `pd.to_datetime()` | Did invalid dates fail loudly? |
| Numeric parsing | `pd.to_numeric()` | Did non-numeric values become visible? |
| Missing labels | `.isna()` | Did mapping create unknown categories? |
| Duplicate responses | `.duplicated()` | Which duplicate rule is justified? |
| Public columns | `.loc[:, columns]` | Are private fields excluded? |

## ⚠️ Common Mistakes

- Cleaning category labels without keeping the mapping.
- Using broad replacement rules that accidentally change valid labels.
- Keeping duplicate rows because the index values are different.
- Publishing email columns because they were "already in the file."
- Converting invalid numbers to missing values without recording the loss.

## 💡 Reminder

Normalize categories with a map you can review. Do not rely on vague text replacement when a controlled category list exists.

## 🧼 Clean-Code Lens

- Store column maps and category maps as named constants.
- Fail fast on unknown category labels.
- Use `.assign()` to make transformation steps easier to review.
- Select public output columns explicitly.
- Return a cleaning log with the cleaned data.

## 🧪 Practice Tasks

1. Add a `channel` column with labels such as `web`, `Website`, and `online`.
2. Add a `CHANNEL_MAP` and fail on unknown channel labels.
3. Change the duplicate rule to keep the latest `submitted_at` row.
4. Add a log message with the final row count.
5. Explain when dropping duplicate response IDs could be unfair.

## ✅ Knowledge Check

1. Why should category standardization use a reviewable map?
2. What does `pd.to_numeric(..., errors="raise")` protect against?
3. Why does the public output exclude `email`?
4. What does `drop_duplicates(subset=["response_id"])` remove?
5. What risk appears if unknown departments are silently converted to missing?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: raw column, inconsistent spelling, controlled output labels
END

TASK 2
BEGIN
  CONSIDER: strip, lower, map, isna unknown check
END

TASK 3
BEGIN
  CONSIDER: sort_values submitted_at, drop_duplicates keep last
END

TASK 4
BEGIN
  CONSIDER: len cleaned, log append, reviewable report
END

TASK 5
BEGIN
  CONSIDER: updated answers, accidental duplicates, respondent fairness
END
```

## 🔗 Resources

- [Python 3.14 `str` documentation](https://docs.python.org/3.14/library/stdtypes.html#text-sequence-type-str)
- [pandas User Guide: Indexing and selecting data](https://pandas.pydata.org/docs/user_guide/indexing.html)
- [pandas API reference: `to_numeric`](https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html)
- [pandas API reference: `DataFrame.drop_duplicates`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.drop_duplicates.html)

## 🧭 Takeaways

- Standardization turns messy labels into predictable analysis inputs.
- Unknown categories should be reviewed, not hidden.
- Deduplication is a business rule, not a button press.
- Private fields should be excluded intentionally from public cleaned output.
