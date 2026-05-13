# Datasets, Features, Labels, And Targets

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain rows, columns, features, labels, and targets.
- Inspect a CSV dataset with Python's standard library.
- Count missing values and label distribution.
- Separate raw data inspection from modeling decisions.
- Recognize why a dataset can be too weak for ML.

## 🧠 Layman Explanation

A dataset is a table of examples. Each row is one example, like one support ticket. Each column is one piece of information about that example, like the ticket category, customer plan, or number of previous replies.

> Key mental model: a dataset is the memory a model learns from, so messy memory produces messy predictions.

The features are the clues the model is allowed to use. The label, sometimes called the target, is the answer the model should learn to predict. If you mix the answer into the clues by accident, the model can look impressive during practice and fail in real life.

## 🌍 Why This Matters

Most beginner ML failures are not advanced math failures. They are data understanding failures:

- The label means different things in different rows.
- Important columns are missing.
- Some rows are duplicates.
- A column leaks the answer.
- Sensitive data appears in a feature without a clear reason.
- The dataset is too small or too imbalanced to support the promised outcome.

Professional ML engineers inspect data before training because training only amplifies the quality of the examples.

## 📚 Concept Walkthrough

| Dataset Part | Meaning | Support-Ticket Example |
|---|---|---|
| Row | One example | One submitted ticket |
| Column | One field | `subject`, `plan`, `priority` |
| Feature | Input clue | `plan`, `message_length`, `category` |
| Label | Known answer | `reviewed_priority` |
| Target | The value to predict | Same as label during supervised learning |
| Missing value | Unknown or blank data | Empty `category` |
| Class balance | How often each label appears | 90 normal, 10 urgent |

## 💻 Code Example

This example inspects a small CSV file without using third-party libraries. Later months will introduce NumPy, pandas, and scikit-learn, but the first professional habit is understanding the table itself.

```python
import csv
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DatasetSummary:
    row_count: int
    columns: list[str]
    missing_by_column: dict[str, int]
    labels: dict[str, int]


def summarize_csv(path: Path, label_column: str) -> DatasetSummary:
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        columns = list(reader.fieldnames or [])

        if label_column not in columns:
            raise ValueError(f"Missing label column: {label_column}")

        missing = Counter({column: 0 for column in columns})
        labels: Counter[str] = Counter()
        row_count = 0

        for row in reader:
            row_count += 1
            for column in columns:
                if not row.get(column, "").strip():
                    missing[column] += 1
            labels[row[label_column].strip() or "<missing>"] += 1

    return DatasetSummary(
        row_count=row_count,
        columns=columns,
        missing_by_column=dict(missing),
        labels=dict(labels),
    )


summary = summarize_csv(Path("support_tickets.csv"), "reviewed_priority")
print(summary)
```

This code does not decide whether the dataset is good. It gathers evidence so a human can make a better decision.

## 🧾 What To Inspect First

| Check | Why It Matters | Warning Sign |
|---|---|---|
| Row count | Tiny datasets create fragile conclusions | Fewer examples than categories |
| Column names | Names reveal intended meaning | `misc1`, `flag2`, unclear abbreviations |
| Missing values | Missingness can create bias | One group has much more missing data |
| Label distribution | Imbalanced labels can hide poor performance | 98% one label |
| Duplicate rows | Duplicates can distort evaluation | Same ticket repeated |
| Sensitive fields | Privacy and legal risks | Email, phone, address, health note |

## ⚠️ Common Mistakes

- Treating the label as just another feature.
- Inspecting only the first five rows and assuming the rest are similar.
- Ignoring blank strings because they are not `None`.
- Assuming column names are truthful without documentation.
- Reporting "accuracy" before checking whether one label dominates the data.

## 💡 Reminder

The first dataset question is not "Can I train a model?" It is "What is in this table, and can I trust it enough to learn from it?"

## 🧼 Clean-Code Lens

- Pass the label column as a parameter instead of hard-coding it everywhere.
- Keep file reading inside one function.
- Return structured summaries instead of printing inside analysis logic.
- Raise clear errors for missing columns.
- Use `pathlib.Path` for readable file handling.

## 🧪 Practice Tasks

1. Create a five-row CSV sketch for a support-ticket priority dataset.
2. Mark which columns are features and which column is the label.
3. Add one missing value and explain how the summary should count it.
4. List two columns that should not be used as features because they are private or unfair.
5. Modify the inspection plan to count duplicate ticket IDs.

## ✅ Knowledge Check

1. What is the difference between a feature and a label?
2. Why can a dataset with many rows still be weak?
3. What does class balance tell you before training?
4. Why should blank strings be treated as missing values?
5. Why is `csv.DictReader` useful for beginner dataset inspection?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: rows, columns, one clear target, realistic ticket fields
END

TASK 2
BEGIN
  CONSIDER: input clues versus reviewed answer
END

TASK 3
BEGIN
  CONSIDER: empty string, strip, missing_by_column counter
END

TASK 4
BEGIN
  CONSIDER: email, phone, precise location, protected attribute
END

TASK 5
BEGIN
  CONSIDER: ticket_id, set of seen IDs, duplicate counter
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `collections.Counter` documentation](https://docs.python.org/3.14/library/collections.html#collections.Counter)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Google Machine Learning Crash Course: Data](https://developers.google.com/machine-learning/crash-course/data-numerical)

## 🧭 Takeaways

- A dataset is a table of examples, not a guarantee of truth.
- Features are clues; labels are the answers used during training.
- Missing values, imbalance, duplicates, and sensitive columns must be inspected early.
- Standard-library inspection builds the mental model that later tools automate.

