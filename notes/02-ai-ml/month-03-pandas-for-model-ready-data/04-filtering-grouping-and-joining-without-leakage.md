# Filtering, Grouping, And Joining Without Leakage

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Filter DataFrame rows with clear boolean conditions.
- Use grouped summaries to inspect data quality.
- Join a lookup table safely.
- Avoid many-to-many joins that duplicate training rows.
- Explain how grouped features and joins can leak future or target information.

## 🧠 Layman Explanation

Filtering is choosing which rows to look at. Grouping is making summaries by category. Joining is attaching information from another table. These are everyday spreadsheet tasks, but in ML they can quietly change what the model sees.

> Key mental model: every filter, group, and join changes the story your dataset tells.

If a join duplicates rows or a grouped summary uses future data, your model can look better in testing than it will in real life.

## 🌍 Why This Matters

Model-ready datasets often combine customer records, ticket records, product tables, region lookups, and previous activity summaries. These transformations are useful, but they can introduce leakage. For example, using a customer's total escalations after the prediction date teaches the model the future.

Good pandas work protects row identity, time boundaries, and label boundaries.

## 📚 Concept Walkthrough

| Operation | Plain Meaning | ML Risk |
|---|---|---|
| Filter | Keep rows that match a rule | Removing hard cases dishonestly |
| Group | Summarize rows by category | Using target or future information |
| Join | Attach columns from another table | Duplicating rows or adding leaked fields |
| One-to-one join | Each key appears once on both sides | Usually easiest to reason about |
| Many-to-many join | Keys repeat on both sides | Can create accidental row explosions |

## 💻 Code Example

```python
import pandas as pd


def build_frames() -> tuple[pd.DataFrame, pd.DataFrame]:
    tickets = pd.DataFrame(
        {
            "ticket_id": ["T-1001", "T-1002", "T-1003", "T-1004"],
            "category": ["billing", "technical", "billing", "account"],
            "region_code": ["NA", "EU", "NA", "LATAM"],
            "message_words": [84, 240, 35, 120],
            "was_escalated": [False, True, False, True],
        }
    )
    regions = pd.DataFrame(
        {
            "region_code": ["NA", "EU", "LATAM"],
            "region_name": ["North America", "Europe", "Latin America"],
        }
    )
    return tickets, regions


def attach_region_names(tickets: pd.DataFrame, regions: pd.DataFrame) -> pd.DataFrame:
    if regions["region_code"].duplicated().any():
        raise ValueError("region lookup must have one row per region_code")
    return tickets.merge(regions, on="region_code", how="left", validate="many_to_one")


tickets, regions = build_frames()

long_messages = tickets[tickets["message_words"] >= 100]
category_summary = (
    tickets.groupby("category", as_index=False)
    .agg(ticket_count=("ticket_id", "count"), average_words=("message_words", "mean"))
    .sort_values("ticket_count", ascending=False)
)
with_regions = attach_region_names(tickets, regions)

print(long_messages)
print(category_summary)
print(with_regions)
```

The join uses `validate="many_to_one"` because many tickets can share one region, but each region code should appear once in the lookup table.

## 🔐 Leakage And Join Safety

| Situation | Safe Question | Risk |
|---|---|---|
| Filtering rows | Would this rule be known before prediction? | Removing failures after seeing labels |
| Grouped summaries | Does this summary use labels or future rows? | Target leakage |
| Lookup join | Is the lookup stable and non-private? | Private or future information attached |
| Repeated keys | Did row count unexpectedly grow? | Many-to-many duplication |
| Missing lookup values | Are unknown categories documented? | Silent missing feature values |

## ⚠️ Common Mistakes

- Filtering out rows because they make metrics worse.
- Creating category averages from the full dataset before splitting.
- Joining account outcomes that were only known after the prediction date.
- Ignoring duplicated keys in lookup tables.
- Forgetting to compare row counts before and after a join.

## 💡 Reminder

A join that changes row count deserves immediate investigation.

## 🧼 Clean-Code Lens

- Put join logic in a named function.
- Validate uniqueness on lookup keys.
- Use pandas merge validation when possible.
- Keep grouped summaries for inspection separate from model features until leakage is reviewed.
- Record row counts before and after filters and joins.

## 🧪 Practice Tasks

1. Add a row-count check after `attach_region_names`.
2. Add a duplicated `region_code` row to the lookup and confirm the function rejects it.
3. Create a grouped summary by `region_code` without using `was_escalated`.
4. Explain why a grouped target rate should be fit on training data only.
5. Add an `unknown` region and document how missing lookups should be handled.

## ✅ Knowledge Check

1. What is the difference between filtering, grouping, and joining?
2. Why can a many-to-many join damage a training dataset?
3. What does `validate="many_to_one"` communicate?
4. How can grouped summaries create target leakage?
5. Why should row counts be checked after joins?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: before len, after len, raise if changed unexpectedly
END

TASK 2
BEGIN
  CONSIDER: duplicated region_code, ValueError, lookup uniqueness
END

TASK 3
BEGIN
  CONSIDER: groupby region_code, count, mean message_words
END

TASK 4
BEGIN
  CONSIDER: label-derived value, validation honesty, training-only fit
END

TASK 5
BEGIN
  CONSIDER: left join, missing region_name, fill unknown, report count
END
```

## 🔗 Resources

- [Python 3.14 data structures tutorial](https://docs.python.org/3.14/tutorial/datastructures.html)
- [pandas indexing and selecting data](https://pandas.pydata.org/docs/user_guide/indexing.html)
- [pandas GroupBy reference](https://pandas.pydata.org/pandas-docs/stable/reference/groupby.html)
- [pandas merge, join, concatenate and compare](https://pandas.pydata.org/docs/user_guide/merging.html)

## 🧭 Takeaways

- Filtering, grouping, and joining are powerful dataset-shaping tools.
- Leakage can enter through summaries and lookup tables, not only model code.
- Join key uniqueness and row-count checks protect dataset integrity.
- Keep inspection summaries separate from training features until reviewed.

