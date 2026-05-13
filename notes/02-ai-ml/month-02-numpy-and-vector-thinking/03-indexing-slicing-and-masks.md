# Indexing, Slicing, And Masks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Select rows, columns, and ranges from a NumPy feature table.
- Use boolean masks to filter examples.
- Explain why masks are safer than deleting rows by hand.
- Preserve feature-column contracts while inspecting subsets.
- Avoid leaking private or future information through careless filters.

## 🧠 Layman Explanation

Indexing is pointing at a specific seat in a theater. Slicing is selecting a row of seats. A mask is a checklist that says which seats are included. In NumPy, masks let you keep or inspect rows based on a condition without manually copying values one at a time.

> Key mental model: a mask is a true-or-false filter lined up with your rows.

If a support dataset has 1,000 rows, a mask can select "enterprise customers" or "tickets with long response delay" in one clear operation.

## 🌍 Why This Matters

Filtering is where many ML mistakes begin. A team might accidentally remove hard examples, inspect validation labels while designing training features, or filter only the rows that make results look good. Professional filtering is documented, repeatable, and honest about why rows are included or excluded.

## 📚 Concept Walkthrough

| Operation | Plain Meaning | Example |
|---|---|---|
| `features[0]` | First row | First ticket's numeric features |
| `features[:, 1]` | Second column | Account age for every ticket |
| `features[:2]` | First two rows | Small inspection sample |
| `features[mask]` | Rows where mask is true | Delayed tickets only |
| `column > 10` | Build a mask | Tickets with more than 10 prior contacts |

## 💻 Code Example

```python
import numpy as np


FEATURE_NAMES = ("message_words", "account_age_days", "previous_tickets", "delay_hours")

features = np.array(
    [
        [120, 45, 2, 3.5],
        [35, 400, 0, 0.2],
        [280, 12, 5, 26.0],
        [90, 80, 1, 8.0],
    ],
    dtype=np.float64,
)

delay_hours = features[:, 3]
delayed_mask = delay_hours > 4.0
delayed_tickets = features[delayed_mask]

print("Feature columns:", FEATURE_NAMES)
print("Delay column:", delay_hours)
print("Delayed rows:")
print(delayed_tickets)
```

The mask has one boolean value per row. It does not change the meaning of the columns; it only chooses which rows to view.

## 🔎 Mask Review Questions

| Question | Why It Matters |
|---|---|
| What condition created this mask? | Reviewers need a clear reason. |
| Does the mask use labels or future outcomes? | That can cause leakage. |
| Are excluded rows documented? | Silent exclusions distort evaluation. |
| Is the mask aligned with rows? | A shifted mask corrupts the subset. |

## ⚠️ Common Mistakes

- Using the wrong column index because feature names are not nearby.
- Filtering out inconvenient examples without documenting why.
- Creating masks from target labels when preparing training features.
- Combining masks without parentheses, which can produce confusing errors.
- Forgetting that filtered arrays are subsets and may no longer represent the whole dataset.

## 💡 Reminder

Every filter should have a reason you would be comfortable writing in a project report.

## 🧼 Clean-Code Lens

- Keep column indexes named or derived from a feature-name lookup.
- Give masks descriptive names like `delayed_mask`.
- Document whether a subset is for inspection, training, or evaluation.
- Avoid filtering on labels unless you are doing a clearly labeled analysis.
- Keep privacy-sensitive rows protected even when making small samples.

## 🧪 Practice Tasks

1. Create a mask for tickets with more than two previous tickets.
2. Create a mask for messages longer than 100 words and delay over four hours.
3. Print the count of rows selected by each mask.
4. Explain why filtering out every delayed ticket before training would be dishonest.
5. Rewrite the column index `3` using a small dictionary built from `FEATURE_NAMES`.

## ✅ Knowledge Check

1. What does `features[:, 1]` select?
2. Why must a mask have the same row length as the feature table?
3. Why are descriptive mask names useful in code review?
4. What kind of mask could accidentally create data leakage?
5. Why should excluded rows be documented?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: previous_tickets column, comparison, boolean mask
END

TASK 2
BEGIN
  CONSIDER: parentheses, ampersand operator, two conditions
END

TASK 3
BEGIN
  CONSIDER: mask.sum(), selected row count
END

TASK 4
BEGIN
  CONSIDER: biased training data, missing hard cases, misleading evaluation
END

TASK 5
BEGIN
  CONSIDER: enumerate feature names, index lookup, readable column access
END
```

## 🔗 Resources

- [Python 3.14 data structures tutorial](https://docs.python.org/3.14/tutorial/datastructures.html)
- [NumPy indexing on ndarrays](https://numpy.org/doc/stable/user/basics.indexing.html)
- [NumPy logic functions](https://numpy.org/doc/stable/reference/routines.logic.html)

## 🧭 Takeaways

- Indexing and slicing select positions; masks select rows by conditions.
- Filtering decisions are modeling decisions, not just code details.
- Good mask names make data preparation easier to review.
- Leakage-safe filtering avoids target labels and future information when building features.
