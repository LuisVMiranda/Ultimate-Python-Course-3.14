# Scaling, Normalization, And Leakage Safety

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why ML features are often scaled.
- Compute training-only mean and standard deviation.
- Apply a fitted transformation to new rows.
- Avoid leakage from validation or future data.
- Save transformation metadata for reproducibility.

## 🧠 Layman Explanation

Scaling is like converting measurements to a shared ruler. If one feature is message words and another is account age in days, their raw numbers can live on very different scales. Normalization helps put them into a more comparable form.

> Key mental model: fit the ruler on training data, then use that same ruler everywhere else.

The dangerous mistake is building the ruler from all data, including validation rows or future examples. That gives the training process information it would not honestly have in real life.

## 🌍 Why This Matters

Many ML methods behave better when numeric features are on similar scales. Even when a later model does not require scaling, documenting transformations makes experiments reproducible. Professional ML work separates fitting a transformation from applying it. That separation prevents leakage and makes production behavior match training behavior.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Safe Rule |
|---|---|---|
| Scaling | Changing numeric range | Document the formula |
| Normalization | Centering and resizing values | Fit on training rows only |
| Mean | Average value | Store it as metadata |
| Standard deviation | Typical spread | Guard against zero values |
| Leakage | Future or target information sneaks in | Keep splits separate |

## 💻 Code Example

```python
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass(frozen=True)
class StandardScaler:
    mean: np.ndarray
    scale: np.ndarray

    @classmethod
    def fit(cls, training_features: np.ndarray) -> "StandardScaler":
        mean = training_features.mean(axis=0)
        scale = training_features.std(axis=0)
        safe_scale = np.where(scale == 0, 1.0, scale)
        return cls(mean=mean, scale=safe_scale)

    def transform(self, features: np.ndarray) -> np.ndarray:
        return (features - self.mean) / self.scale

    def save_metadata(self, path: Path, feature_names: tuple[str, ...]) -> None:
        payload = {
            "feature_names": list(feature_names),
            "mean": self.mean.tolist(),
            "scale": self.scale.tolist(),
        }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


FEATURE_NAMES = ("message_words", "account_age_days", "previous_tickets")

training = np.array(
    [
        [120, 45, 2],
        [35, 400, 0],
        [280, 12, 5],
    ],
    dtype=np.float64,
)

validation = np.array([[90, 80, 1]], dtype=np.float64)

scaler = StandardScaler.fit(training)
scaled_validation = scaler.transform(validation)

print(scaled_validation)
```

The scaler learns mean and scale from `training` only. Validation rows are transformed with the already-fitted values.

## 🔐 Leakage-Safe Workflow

| Step | Safe Behavior | Leakage Risk |
|---|---|---|
| Split rows | Decide training and validation first | Split after inspecting outcomes |
| Fit scaler | Use training rows only | Use all rows |
| Transform validation | Reuse training metadata | Recompute validation mean |
| Save metadata | Store feature order and scale values | Rely on memory or notebook state |

## ⚠️ Common Mistakes

- Normalizing the whole dataset before splitting.
- Recomputing scaling values separately for validation data.
- Forgetting to save feature order with transformation metadata.
- Dividing by zero when a training column has no variation.
- Treating transformed values as more accurate than the original data.

## 💡 Reminder

Any transformation that learns from data must learn from training data only.

## 🧼 Clean-Code Lens

- Separate `fit` from `transform`.
- Make transformation metadata serializable.
- Store feature names with learned values.
- Guard against zero standard deviation.
- Write tests with tiny arrays where expected transformed values are clear.

## 🧪 Practice Tasks

1. Add a validation check that rejects a different number of columns in `transform`.
2. Save scaler metadata to a JSON file and inspect the keys.
3. Explain why fitting on validation rows would make evaluation too optimistic.
4. Create a training array where one column is constant and confirm `safe_scale` avoids division by zero.
5. Write a short note describing which split was used to fit the scaler.

## ✅ Knowledge Check

1. Why do ML projects scale numeric features?
2. What is the difference between fitting and transforming?
3. Why is fitting on all rows a leakage problem?
4. Why should feature names be saved with scaler metadata?
5. What does `np.where(scale == 0, 1.0, scale)` protect against?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: features.shape[1], mean length, clear ValueError
END

TASK 2
BEGIN
  CONSIDER: feature_names, mean, scale, JSON review
END

TASK 3
BEGIN
  CONSIDER: future information, validation honesty, optimistic metrics
END

TASK 4
BEGIN
  CONSIDER: constant column, standard deviation zero, safe scale one
END

TASK 5
BEGIN
  CONSIDER: training rows only, split date or rule, reproducibility
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [NumPy statistics routines](https://numpy.org/doc/stable/reference/routines.statistics.html)
- [Google Machine Learning Crash Course: Data splits](https://developers.google.com/machine-learning/crash-course/overfitting/dividing-datasets)

## 🧭 Takeaways

- Scaling is a reusable transformation, not a one-off math trick.
- Training data fits the transformation; validation and future data only receive it.
- Saving metadata keeps experiments reproducible.
- Leakage safety is part of feature engineering, not just model evaluation.
