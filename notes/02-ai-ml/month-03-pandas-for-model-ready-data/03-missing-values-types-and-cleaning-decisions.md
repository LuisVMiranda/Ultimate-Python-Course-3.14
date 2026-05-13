# Missing Values, Types, And Cleaning Decisions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Inspect missing values in a pandas DataFrame.
- Convert columns to useful dtypes intentionally.
- Make simple, documented cleaning decisions.
- Avoid filling missing labels or private identifiers carelessly.
- Create a cleaning report that future model work can review.

## 🧠 Layman Explanation

Missing data is not just an empty cell. It is a question. Did the customer skip a field? Did the export fail? Does blank mean zero? Does blank mean unknown? A good developer does not guess silently.

> Key mental model: every missing value needs a decision, and every decision needs a reason.

pandas gives you tools to find and handle missing values, but you are responsible for choosing what the handling means.

## 🌍 Why This Matters

Models learn from patterns in data. If you fill missing account age with zero, the model may learn that missing means a brand-new account. If you drop every row with one blank field, you may remove an important group of users. If you fill missing labels, you may create fake ground truth.

Professional data cleaning is a mix of technical skill and judgment.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Missing value | Unknown or unavailable value | Decide whether to fill, drop, or investigate |
| dtype | Column representation | Keep numbers, booleans, dates, and text honest |
| Nullable type | Type that can represent missingness | Preserve meaning while cleaning |
| Imputation | Filling missing values | Use only when the fill rule is justified |
| Cleaning report | Written record of choices | Make model preparation reviewable |

## 💻 Code Example

```python
from io import StringIO

import pandas as pd


def load_raw_tickets() -> pd.DataFrame:
    csv_text = """ticket_id,category,message_words,account_age_days,was_escalated
T-1001,billing,84,120,false
T-1002,technical,,14,true
T-1003,,35,460,false
T-1004,billing,120,,true
"""
    return pd.read_csv(StringIO(csv_text))


def clean_tickets(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, object]]:
    cleaned = raw.copy()
    report: dict[str, object] = {
        "starting_rows": int(len(cleaned)),
        "missing_before": cleaned.isna().sum().to_dict(),
    }

    cleaned["category"] = (
        cleaned["category"]
        .astype("string")
        .str.strip()
        .str.lower()
        .replace("", pd.NA)
        .fillna("unknown")
    )
    cleaned["message_words"] = pd.to_numeric(cleaned["message_words"], errors="coerce")
    cleaned["account_age_days"] = pd.to_numeric(cleaned["account_age_days"], errors="coerce")
    cleaned["was_escalated"] = cleaned["was_escalated"].astype("boolean")

    median_words = cleaned["message_words"].median()
    cleaned["message_words"] = cleaned["message_words"].fillna(median_words)

    cleaned = cleaned.dropna(subset=["account_age_days", "was_escalated"])

    report["median_message_words"] = float(median_words)
    report["ending_rows"] = int(len(cleaned))
    report["missing_after"] = cleaned.isna().sum().to_dict()
    return cleaned, report


raw_tickets = load_raw_tickets()
cleaned_tickets, cleaning_report = clean_tickets(raw_tickets)

print(cleaned_tickets)
print(cleaning_report)
```

The example fills missing `message_words` with a median but drops rows missing `account_age_days` or the label. That is a teaching choice, not a universal law. Real projects must justify it.

## 🧹 Cleaning Decision Table

| Column | Example Problem | Possible Decision | Reason To Document |
|---|---|---|---|
| `category` | Blank category | Fill with `unknown` | Unknown may be meaningful |
| `message_words` | Missing count | Fill with training median | Keeps row while reducing outlier impact |
| `account_age_days` | Missing numeric value | Drop or investigate | Account age may be important |
| `was_escalated` | Missing label | Drop from supervised training | Fake labels damage evaluation |
| `ticket_id` | Identifier | Keep for audit only | Should not become a model feature |

## ⚠️ Common Mistakes

- Filling missing labels with the most common label.
- Using `0` as a fill value without checking whether zero has real meaning.
- Cleaning training and validation together before splitting.
- Forgetting that string cleanup can merge categories.
- Treating dtype conversion warnings as minor formatting issues.

## 💡 Reminder

Missing values are evidence. Do not erase evidence until you understand what it means.

## 🧼 Clean-Code Lens

- Return both cleaned data and a cleaning report.
- Use `copy()` before changing a DataFrame that represents raw input.
- Convert dtypes intentionally with readable steps.
- Keep label handling stricter than feature handling.
- Write tests for the cleaning rules using tiny DataFrames.

## 🧪 Practice Tasks

1. Add a `channel` column and normalize blanks to `unknown`.
2. Add a report field that counts how many rows were dropped.
3. Explain why missing `was_escalated` should not be filled.
4. Change the median-fill rule to leave `message_words` missing and document the tradeoff.
5. Write a tiny test case where a whitespace-only category becomes `unknown`.

## ✅ Knowledge Check

1. Why is a missing value a question rather than just an empty cell?
2. What risk comes from filling missing labels?
3. Why should dtype conversion happen before feature engineering?
4. When might dropping rows introduce bias?
5. What should a cleaning report contain?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: astype string, strip, lower, replace blank, fill unknown
END

TASK 2
BEGIN
  CONSIDER: starting_rows, ending_rows, subtraction
END

TASK 3
BEGIN
  CONSIDER: fake ground truth, supervised learning, evaluation trust
END

TASK 4
BEGIN
  CONSIDER: missing indicator, model later, more honest but more complex
END

TASK 5
BEGIN
  CONSIDER: input "   ", strip, replace empty with missing or unknown
END
```

## 🔗 Resources

- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [pandas working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)
- [pandas nullable integer data type](https://pandas.pydata.org/docs/user_guide/integer_na.html)
- [pandas nullable Boolean data type](https://pandas.pydata.org/docs/user_guide/boolean.html)

## 🧭 Takeaways

- Missing data carries meaning.
- Cleaning rules should be explicit and reviewable.
- Labels deserve stricter treatment than ordinary features.
- A cleaning report turns data preparation into professional evidence.
