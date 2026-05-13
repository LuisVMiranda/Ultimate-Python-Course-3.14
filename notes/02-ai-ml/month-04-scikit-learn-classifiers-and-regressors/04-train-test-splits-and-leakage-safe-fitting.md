# Train/Test Splits And Leakage-Safe Fitting

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why validation data must stay separate from training decisions.
- Use `train_test_split` with reproducible settings.
- Fit preprocessing only on training data.
- Recognize common leakage patterns in ML workflows.
- Use a scikit-learn pipeline to reduce accidental leakage.

## 🧠 Layman Explanation

Imagine giving a student the final exam answer key while they study, then claiming the exam score proves learning. That is what leakage does to ML evaluation. The model appears stronger because information from the validation or future world slipped into training.

> Key mental model: validation data is the unopened exam envelope, not extra practice material.

Splitting data is not only a technical step. It is an honesty boundary.

## 🌍 Why This Matters

Leakage is one of the most common reasons ML projects fail after deployment. A model can look excellent in a notebook but collapse in production because it learned from future values, identifiers, post-decision outcomes, or preprocessing fit on all rows.

Professional teams protect split boundaries, document them, and review every transformation that learns from data.

## 📚 Concept Walkthrough

| Leakage Pattern | What Went Wrong | Safer Habit |
|---|---|---|
| Scaling before split | Validation statistics influenced training workflow | Fit scaler inside a pipeline on training rows |
| Future feature | Feature is known only after the decision | Remove it from model input |
| Identifier feature | Model memorizes row or person identity | Keep IDs only for audit, not prediction |
| Repeated validation tuning | Validation set becomes a training assistant | Save final test set for later independent review |
| Target-derived feature | Feature contains the answer indirectly | Review feature meaning, timing, and source |

## 💻 Code Example

```python
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def build_feature_rows() -> tuple[list[list[float]], list[bool]]:
    features = [
        [84, 120, 1],
        [240, 14, 6],
        [35, 460, 0],
        [120, 90, 4],
        [70, 300, 1],
        [180, 20, 5],
        [55, 800, 0],
        [145, 45, 3],
        [90, 210, 2],
        [260, 10, 7],
        [40, 600, 0],
        [160, 30, 4],
    ]
    labels = [False, True, False, True, False, True, False, True, False, True, False, True]
    return features, labels


def train_leakage_safe_classifier() -> float:
    features, labels = build_feature_rows()
    x_train, x_valid, y_train, y_valid = train_test_split(
        features,
        labels,
        test_size=0.25,
        random_state=42,
        stratify=labels,
    )

    model = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1_000),
    )
    model.fit(x_train, y_train)
    predictions = model.predict(x_valid)
    return accuracy_score(y_valid, predictions)


print(f"Validation accuracy: {train_leakage_safe_classifier():.2f}")
```

The scaler is inside the pipeline. During `fit`, it learns averages and standard deviations from `x_train` only. During `predict`, it applies those training statistics to `x_valid`.

## 🧭 Split Decisions

| Decision | Beginner Default | Why |
|---|---|---|
| `random_state` | Fixed integer | Makes examples reproducible |
| `stratify` | Use for classification when class counts allow | Preserves class balance |
| Validation size | 20 to 30 percent for small examples | Leaves enough training rows while keeping a check set |
| Sort-based split | Use only when it represents real deployment timing | Avoids random future leakage in time-sensitive data |
| Final test set | Save for later, larger projects | Protects final approval from tuning bias |

## ⚠️ Common Mistakes

- Calling `fit_transform` on the full dataset before splitting.
- Including fields such as `resolved_at`, `refund_was_given`, or `agent_notes_after_close`.
- Using a customer email hash as a feature and accidentally teaching memorization.
- Trying many model settings until validation looks good, then reporting it as independent.
- Forgetting that pandas cleaning steps can also leak when fit on all rows.

## 💡 Reminder

Any step that learns a statistic from data belongs inside the training boundary.

## 🧼 Clean-Code Lens

- Put the split near the start of the modeling workflow.
- Keep timing notes for every feature.
- Use pipelines for learned preprocessing.
- Name validation variables clearly so they are not reused as training data.
- Document which fields were excluded and why.

## 🧪 Practice Tasks

1. Add a comment beside each feature explaining when it becomes available.
2. Remove a fictional future feature named `resolution_minutes` from the feature list.
3. Change `test_size` to `0.33` and explain the tradeoff.
4. Write a leakage review checklist for a teammate.
5. Add a validation guard that rejects feature rows with a different length.

## ✅ Knowledge Check

1. Why is validation data compared to an unopened exam envelope?
2. Why is fitting a scaler before splitting a leakage risk?
3. What does `stratify` help protect in classification splits?
4. Why can an identifier feature make validation performance misleading?
5. What kinds of transformations must be fit only on training rows?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: before ticket close, before escalation decision, no future fields
END

TASK 2
BEGIN
  CONSIDER: future outcome, target-adjacent data, remove from X
END

TASK 3
BEGIN
  CONSIDER: more validation rows, fewer training rows, noisier small data
END

TASK 4
BEGIN
  CONSIDER: timing, identifiers, target-derived fields, preprocessing fit boundary
END

TASK 5
BEGIN
  CONSIDER: expected length, loop rows, raise ValueError
END
```

## 🔗 Resources

- [Python 3.14 data structures tutorial](https://docs.python.org/3.14/tutorial/datastructures.html)
- [scikit-learn `train_test_split`](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.train_test_split.html)
- [scikit-learn `Pipeline`](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.Pipeline.html)
- [scikit-learn `StandardScaler`](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html)
- [Google Machine Learning Crash Course: Data splits](https://developers.google.com/machine-learning/crash-course/overfitting/dividing-datasets)

## 🧭 Takeaways

- Splits are honesty boundaries.
- Validation rows must not shape training-only statistics.
- Pipelines reduce accidental preprocessing leakage.
- Feature timing and identifier review are part of model quality.

