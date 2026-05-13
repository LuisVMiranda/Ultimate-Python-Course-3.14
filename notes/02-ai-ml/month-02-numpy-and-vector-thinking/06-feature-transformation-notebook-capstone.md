# Feature Transformation Notebook Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a small feature transformation workflow for AI/ML preparation.
- Validate numeric arrays before transformation.
- Build derived features with NumPy operations.
- Fit and apply leakage-safe normalization.
- Produce a notebook-style Markdown report with transformation metadata.

## 🧠 Layman Explanation

This capstone is a rehearsal for real ML notebooks. A professional notebook is not just a page where code happens. It is a story of decisions: what data was loaded, what was checked, what was transformed, what was saved, and what risks remain.

> Key mental model: a good feature notebook should let another person repeat the transformation and understand its limits.

You will not train a model yet. You will prepare numeric features so later lessons can train models on data that has a clear contract.

## 🌍 Why This Matters

Many AI projects fail before model training because feature preparation is undocumented. A notebook may work on one laptop but hide split leakage, private columns, changed feature order, or manual cleanup. Job-ready learners need to show disciplined preparation: validation, metadata, reproducibility, and honest limitations.

## 📚 Concept Walkthrough

| Project Piece | Requirement | Professional Reason |
|---|---|---|
| Input | Small support-ticket numeric rows | Keeps the project inspectable |
| Feature contract | Tuple of feature names | Preserves column meaning |
| Validation | Shape, dtype, finite values | Catches broken exports early |
| Derived features | At least two new columns | Practices vector thinking |
| Scaling | Fit on training only | Prevents leakage |
| Output | JSON metadata and Markdown report | Makes work reproducible |

## 💻 Code Example

```python
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np


RAW_FEATURES = (
    "message_words",
    "account_age_days",
    "previous_tickets",
    "delay_hours",
)


@dataclass(frozen=True)
class TransformationBundle:
    feature_names: tuple[str, ...]
    mean: np.ndarray
    scale: np.ndarray


def validate_features(features: np.ndarray, expected_columns: int) -> None:
    if features.ndim != 2:
        raise ValueError("features must be a two-dimensional table")
    if features.shape[1] != expected_columns:
        raise ValueError("features do not match the expected column count")
    if not np.issubdtype(features.dtype, np.number):
        raise TypeError("features must be numeric")
    if not np.isfinite(features).all():
        raise ValueError("features contain nan or infinity")


def add_derived_features(features: np.ndarray) -> tuple[np.ndarray, tuple[str, ...]]:
    message_words = features[:, 0]
    account_age_days = features[:, 1]
    previous_tickets = features[:, 2]
    delay_hours = features[:, 3]

    account_age_weeks = account_age_days / 7
    tickets_per_week = previous_tickets / np.maximum(account_age_weeks, 1)
    long_delay_flag = (delay_hours > 12).astype(np.float64)

    derived = np.column_stack([features, account_age_weeks, tickets_per_week, long_delay_flag])
    names = RAW_FEATURES + ("account_age_weeks", "tickets_per_week", "long_delay_flag")
    return derived, names


def fit_transformer(training_features: np.ndarray, names: tuple[str, ...]) -> TransformationBundle:
    mean = training_features.mean(axis=0)
    scale = np.where(training_features.std(axis=0) == 0, 1.0, training_features.std(axis=0))
    return TransformationBundle(feature_names=names, mean=mean, scale=scale)


def transform(features: np.ndarray, bundle: TransformationBundle) -> np.ndarray:
    if features.shape[1] != len(bundle.feature_names):
        raise ValueError("features do not match fitted transformation metadata")
    return (features - bundle.mean) / bundle.scale


def save_metadata(bundle: TransformationBundle, path: Path) -> None:
    payload = {
        "feature_names": list(bundle.feature_names),
        "mean": bundle.mean.tolist(),
        "scale": bundle.scale.tolist(),
        "notes": "Fit on training rows only. Do not recompute on validation rows.",
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


training_raw = np.array(
    [
        [120, 45, 2, 3.5],
        [35, 400, 0, 0.2],
        [280, 12, 5, 26.0],
    ],
    dtype=np.float64,
)

validation_raw = np.array([[90, 80, 1, 8.0]], dtype=np.float64)

validate_features(training_raw, len(RAW_FEATURES))
validate_features(validation_raw, len(RAW_FEATURES))

training_ready, ready_names = add_derived_features(training_raw)
validation_ready, _ = add_derived_features(validation_raw)

bundle = fit_transformer(training_ready, ready_names)
scaled_validation = transform(validation_ready, bundle)

print("Ready features:", ready_names)
print("Scaled validation row:", scaled_validation.round(3))
```

This example has enough structure to become a notebook cell sequence later: load, validate, derive, fit, transform, save metadata, and report risks.

## 📓 Notebook-Style Report Outline

| Section | What To Write |
|---|---|
| Goal | What prediction task this transformation prepares for |
| Input contract | Raw feature names, row meaning, excluded private fields |
| Validation checks | Shape, dtype, finite values, row count |
| Derived features | Formula and reason for each new column |
| Leakage controls | Training-only fitting and validation-only transform |
| Limitations | Small sample, unreviewed weights, missing text quality checks |

## ⚠️ Common Mistakes

- Calling the capstone a model even though no model is trained yet.
- Saving transformed data without feature names.
- Recomputing scaler values on validation data.
- Forgetting to mention excluded private fields.
- Writing a notebook report that shows results but not assumptions.

## 💡 Reminder

A transformation report should make your future model experiment easier to repeat and easier to challenge.

## 🧼 Clean-Code Lens

- Keep validation, derivation, fitting, transformation, and saving in separate functions.
- Store metadata beside transformed outputs.
- Use plain formulas for derived features.
- Prefer small arrays while learning so expected results are inspectable.
- Document privacy and leakage decisions in the report, not only in code comments.

## 🧪 Practice Tasks

1. Add one more derived feature named `message_words_per_delay_hour` with a safe denominator.
2. Save transformation metadata to `feature_transform_metadata.json`.
3. Draft the Markdown report outline for this capstone.
4. Add a validation rule that rejects arrays with fewer than two training rows.
5. Explain which fields should stay out of this numeric feature table and why.

## ✅ Knowledge Check

1. Why does this capstone stop before model training?
2. What metadata is required to repeat the transformation later?
3. Why should derived feature formulas be documented?
4. What is the leakage risk in recomputing scale values on validation data?
5. How does this project prepare for pandas and scikit-learn later?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: message_words, delay_hours, np.maximum delay denominator
END

TASK 2
BEGIN
  CONSIDER: JSON path, feature_names, mean, scale, notes
END

TASK 3
BEGIN
  CONSIDER: goal, input contract, validation, derived features, leakage, limits
END

TASK 4
BEGIN
  CONSIDER: training_features.shape[0], ValueError, unreliable statistics
END

TASK 5
BEGIN
  CONSIDER: email, name, ticket text, account ID, privacy, unnecessary identity
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [NumPy array manipulation routines](https://numpy.org/doc/stable/reference/routines.array-manipulation.html)
- [NumPy absolute beginner guide](https://numpy.org/doc/stable/user/absolute_beginners.html)

## 🧭 Takeaways

- Feature preparation is real engineering work, even before model training.
- Transformation metadata protects reproducibility.
- Leakage-safe scaling must fit on training data only.
- A strong notebook-style report explains decisions, not just outputs.
