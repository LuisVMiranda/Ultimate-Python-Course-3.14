# Missing Values, Counts, And Simple Summaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain missing values in plain language.
- Count rows, blanks, and categories.
- Compute simple numeric summaries safely.
- Separate descriptive summaries from conclusions.
- Build a reusable column summary function.

## 🧠 Layman Explanation

A missing value is a blank, unknown, or unavailable value. It does not always mean zero. If a sale amount is blank, that could mean the sale was not recorded, the export failed, the order was canceled, or the value is private.

> Key mental model: missing means "we need context," not "pretend it is zero."

Simple summaries help you understand a column before making charts or decisions. Counts, minimums, maximums, and averages are first-pass inspection tools.

## 🌍 Why This Matters

Reports often fail because nobody checked missing values. A dashboard can show a beautiful average response time while excluding half the rows. A professional analyst states how many values were available before presenting the summary.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Missing value | Blank or unavailable cell | Count before summarizing |
| Category count | How often each label appears | Region or status distribution |
| Mean | Arithmetic average | Typical amount, with caveats |
| Median | Middle value | More stable when outliers exist |
| Minimum/maximum | Smallest/largest values | Find suspicious ranges |

## 💻 Code Example

```python
from collections import Counter
from decimal import Decimal
from statistics import mean, median


def summarize_amounts(values: list[Decimal]) -> dict[str, str | int]:
    if not values:
        return {"count": 0, "message": "No valid amount values"}

    return {
        "count": len(values),
        "minimum": str(min(values)),
        "maximum": str(max(values)),
        "mean": str(mean(values)),
        "median": str(median(values)),
    }


def count_categories(rows: list[dict[str, str]], column: str) -> dict[str, int]:
    counts = Counter()

    for row in rows:
        value = row.get(column, "").strip()
        if value:
            counts[value] += 1

    return dict(counts)


amounts = [Decimal("120.50"), Decimal("89.99"), Decimal("42.00")]
rows = [
    {"region": "North"},
    {"region": "South"},
    {"region": "North"},
    {"region": ""},
]

print(summarize_amounts(amounts))
print(count_categories(rows, "region"))
```

The numeric summary returns strings for `Decimal` values so the result can later be saved cleanly as JSON.

## 📊 Summary Review

| Summary | Useful For | Limitation |
|---|---|---|
| Row count | Scope of dataset | Does not prove quality |
| Missing count | Completeness check | Needs business context |
| Category count | Distribution review | Misspellings split categories |
| Mean | Quick central tendency | Sensitive to outliers |
| Median | Robust center | Does not show full spread |

## ⚠️ Common Mistakes

- Treating blanks as zero without a documented reason.
- Reporting averages without saying how many valid values were used.
- Ignoring category spelling differences such as `North` and `north`.
- Treating descriptive statistics as proof of cause.
- Hiding rows that failed conversion.

## 💡 Reminder

Every summary should carry its denominator: how many rows or valid values supported it?

## 🧼 Clean-Code Lens

- Keep missing-value rules explicit.
- Return structured dictionaries, not loose print statements.
- Convert values before summary functions receive them.
- Use `median` when outliers may distort the mean.
- Keep category normalization simple and documented.

## 🧪 Practice Tasks

1. Write a function that counts blank values in a chosen column.
2. Normalize region names with `.strip().title()` and compare counts before and after.
3. Add a `valid_count` and `missing_count` to a numeric summary.
4. Write a short warning for a report where 40% of amounts are missing.
5. Explain why a high average sale amount does not prove a region is managed better.

## ✅ Knowledge Check

1. Why is a missing value not the same as zero?
2. What does a category count reveal?
3. Why can the mean be misleading?
4. Why should a summary include a valid-value count?
5. What is the difference between description and explanation?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: loop rows, get column, strip, blank count
END

TASK 2
BEGIN
  CONSIDER: normalization rule, before counts, after counts
END

TASK 3
BEGIN
  CONSIDER: total rows, parsed values, missing or invalid values
END

TASK 4
BEGIN
  CONSIDER: limitation statement, do not overclaim
END

TASK 5
BEGIN
  CONSIDER: correlation, missing data, sample size, other factors
END
```

## 🔗 Resources

- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [Python 3.14 `collections.Counter` documentation](https://docs.python.org/3.14/library/collections.html#collections.Counter)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)

## 🧭 Takeaways

- Missing values are evidence that needs interpretation.
- Counts and summaries are inspection tools.
- Means, medians, and category counts answer different questions.
- Honest summaries include limitations.
