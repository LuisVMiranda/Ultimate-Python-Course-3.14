# Retraining Workflows And Data Contracts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why retraining needs a workflow, not just a notebook rerun.
- Define a feature contract for a small ML project.
- Validate required columns before training.
- Produce a retraining report with data version and metric evidence.
- Identify privacy and stability risks in retraining loops.

## 🧠 Layman Explanation

Retraining is like replacing a store's price labels. You need to know which labels changed, who checked them, and whether the checkout system still reads them correctly. In ML, the "labels" are data rows, feature columns, model settings, and validation results.

> Key mental model: retraining is a controlled update, not a fresh experiment every time.

A data contract says what the training data must contain before the pipeline is allowed to run. Without that contract, a missing column or renamed label can quietly produce a broken model.

## 🌍 Why This Matters

Professional ML systems rarely stay frozen forever. New support tickets arrive, customer behavior changes, and product workflows evolve. Retaining old training scripts without a retraining process leads to fragile work: nobody knows which data was used, whether the split changed, or whether the new model is better.

A small project can still model the right habits: validate schema, record a data version, train deterministically, evaluate honestly, and write a report.

## 📚 Concept Walkthrough

| Workflow Piece | Question It Answers | Example |
|---|---|---|
| Data contract | What columns and types are required? | `message_words`, `plan`, `was_escalated` |
| Data version | Which snapshot was used? | `support-tickets-2026-05-02` |
| Split policy | How was validation protected? | Stratified 75/25 split |
| Training settings | How can this run be repeated? | Random state and estimator parameters |
| Report | What changed and is it acceptable? | F1 score, risks, recommendation |

The contract should reject missing columns before modeling begins. Fast failure is better than a silent wrong model.

## 💻 Code Example

```python
from dataclasses import dataclass

import pandas as pd


REQUIRED_COLUMNS = {
    "message_words",
    "account_age_days",
    "previous_tickets",
    "plan",
    "channel",
    "was_escalated",
}


@dataclass(frozen=True)
class DataContract:
    required_columns: set[str]
    target_column: str
    data_version: str


def validate_training_frame(frame: pd.DataFrame, contract: DataContract) -> None:
    missing_columns = contract.required_columns - set(frame.columns)
    if missing_columns:
        names = ", ".join(sorted(missing_columns))
        raise ValueError(f"training data is missing required columns: {names}")

    if frame.empty:
        raise ValueError("training data is empty")

    if frame[contract.target_column].isna().any():
        raise ValueError("target column contains missing labels")

    if (frame["message_words"] < 0).any() or (frame["previous_tickets"] < 0).any():
        raise ValueError("count features must be nonnegative")


def build_training_report(contract: DataContract, validation_f1: float) -> dict[str, object]:
    return {
        "data_version": contract.data_version,
        "target_column": contract.target_column,
        "required_columns": sorted(contract.required_columns),
        "validation_metric": {"f1": validation_f1},
        "decision": "review_before_release",
        "risk_notes": [
            "Small learning dataset; do not deploy from this report alone.",
            "Raw support text and customer identifiers must remain outside the public artifact.",
        ],
    }


training_data = pd.DataFrame(
    [
        {"message_words": 80, "account_age_days": 120, "previous_tickets": 1, "plan": "basic", "channel": "email", "was_escalated": 0},
        {"message_words": 240, "account_age_days": 14, "previous_tickets": 6, "plan": "enterprise", "channel": "chat", "was_escalated": 1},
    ]
)
contract = DataContract(
    required_columns=REQUIRED_COLUMNS,
    target_column="was_escalated",
    data_version="support-tickets-training-v1",
)
validate_training_frame(training_data, contract)
print(build_training_report(contract, validation_f1=0.80))
```

This example validates only a few rules because it is a beginner lesson. A stronger project would also check dtypes, allowed category values, duplicate records, label distribution, and split stability.

## ⚠️ Common Mistakes

- Retraining without recording which data snapshot was used.
- Letting missing target labels pass into training.
- Treating a column rename as a harmless change.
- Publishing raw rows as proof instead of aggregate report evidence.
- Automatically replacing a model because one metric improved slightly.

## 💡 Reminder

Every retraining run should leave evidence that another person can inspect.

## 🧼 Clean-Code Lens

- Represent contract settings as data, not scattered comments.
- Validate before splitting or fitting.
- Keep report generation separate from training code.
- Use stable key names in JSON reports.
- Make retraining decisions explicit: release, revise, collect data, or stop.

## 🧪 Practice Tasks

1. Add an allowed-values check for `plan`.
2. Add a `row_count` field to the retraining report.
3. Add a warning note when one class has fewer than five examples.
4. Add a `pipeline_version` field to the contract.
5. Explain why raw support text should not appear in a public retraining report.

## ✅ Knowledge Check

1. What is a data contract?
2. Why should missing columns fail before model fitting?
3. What does a data version help reviewers understand?
4. Why is retraining not automatically the same as improvement?
5. What kind of evidence should a public portfolio report avoid?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: set of allowed plans, unknown values, clear error
END

TASK 2
BEGIN
  CONSIDER: len(frame), report key, stable JSON field
END

TASK 3
BEGIN
  CONSIDER: value_counts, minority class, risk_notes
END

TASK 4
BEGIN
  CONSIDER: dataclass field, report field, semantic version
END

TASK 5
BEGIN
  CONSIDER: privacy, memorization, customer trust, aggregate evidence
END
```

## 🔗 Resources

- [Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [scikit-learn user guide: Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html)
- [pandas documentation: Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)

## 🧭 Takeaways

- Retraining needs repeatable inputs, settings, and evidence.
- Data contracts catch broken training data early.
- Reports should record data version, target, metrics, and risks.
- Privacy review is part of retraining, not an afterthought.

