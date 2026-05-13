# Pipelines As Repeatable Workflows

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a machine-learning pipeline in everyday language.
- Describe how pipelines reduce training-serving drift.
- Build a small scikit-learn pipeline with scaling and classification.
- Identify leakage caused by preprocessing outside the pipeline.
- Review a pipeline for clean-code, privacy, and reproducibility concerns.

## 🧠 Layman Explanation

A pipeline is a recipe card for model training. Instead of saying, "clean the data somehow, scale it somehow, then train the model," the pipeline stores the exact sequence of steps.

> Key mental model: a pipeline keeps the same preparation steps attached to the model, so the model does not learn under one set of rules and predict under another.

Think of a cafe that always prepares coffee with the same grinder setting, water amount, and brew time. If every employee improvises those steps, customers get inconsistent results. ML pipelines exist to make the preparation repeatable.

## 🌍 Why This Matters

Earlier lessons trained models directly. That is useful for learning, but professional ML work needs repeatability. A teammate should be able to rerun training, inspect the feature steps, and understand exactly what happened before the estimator saw the data.

Pipelines also protect validation boundaries. If you scale all rows before splitting training and validation data, the validation rows quietly influence the training process. That is data leakage. A pipeline fits preprocessing only on the training side during model fitting and then applies the learned transformation to validation or future rows.

## 📚 Concept Walkthrough

| Pipeline Idea | Plain Meaning | Professional Use |
|---|---|---|
| Transformer | Step that changes features | Scale numbers, encode categories, fill missing values |
| Estimator | Step that learns from data | Classifier, regressor, clustering model |
| Fit | Learn settings from training data | Learn means, vocabulary, coefficients, tree splits |
| Transform | Apply learned preparation rules | Scale validation rows with training means |
| Predict | Produce model output | Class, probability, score, or numeric estimate |

The most important habit is to separate raw feature construction from model training. The pipeline should receive already-approved columns, then handle the repeatable preprocessing and modeling steps.

## 💻 Code Example

```python
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def build_support_ticket_rows() -> tuple[list[list[float]], list[int]]:
    features = [
        [80, 120, 1],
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
    labels = [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1]
    return features, labels


def train_pipeline() -> dict[str, object]:
    features, labels = build_support_ticket_rows()
    x_train, x_valid, y_train, y_valid = train_test_split(
        features,
        labels,
        test_size=0.25,
        random_state=42,
        stratify=labels,
    )

    pipeline = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1_000),
    )
    pipeline.fit(x_train, y_train)

    predictions = pipeline.predict(x_valid)
    return {
        "validation_accuracy": accuracy_score(y_valid, predictions),
        "training_rows": len(x_train),
        "validation_rows": len(x_valid),
        "pipeline_steps": list(pipeline.named_steps),
    }


report = train_pipeline()
print(report)
```

The `StandardScaler` learns scaling settings from the training rows only. The logistic regression model then learns from the scaled training rows. When validation rows are predicted, the pipeline applies the training scaling rules before predicting.

## ⚠️ Common Mistakes

- Scaling all data before the train-validation split.
- Keeping preprocessing in notebook cells that are not part of the saved workflow.
- Changing feature order between training and prediction.
- Using private text or identifiers as quick features without a privacy review.
- Calling a pipeline reproducible without recording the split settings and package versions.

## 💡 Reminder

The model and its preprocessing rules should travel together.

## 🧼 Clean-Code Lens

- Keep data loading separate from pipeline construction.
- Give every step a clear responsibility.
- Store feature names outside the model code.
- Record split settings and model settings in a report.
- Treat raw text, identifiers, and customer data as sensitive even in small examples.

## 🧪 Practice Tasks

1. Add a `previous_refunds` feature and explain why it might be sensitive.
2. Change the classifier to `LogisticRegression(max_iter=2_000)` and record the setting.
3. Add a check that rejects an empty feature table before splitting.
4. Write one sentence explaining why scaling before splitting is leakage.
5. Add `pipeline_steps` to a JSON report.

## ✅ Knowledge Check

1. What is the everyday purpose of a pipeline?
2. Why should a scaler learn from training rows only?
3. What can go wrong if feature order changes after training?
4. Why is a notebook-only preprocessing step hard to review?
5. What privacy issue could appear in a support-ticket feature table?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: money-like behavior, customer status, bias, business policy
END

TASK 2
BEGIN
  CONSIDER: estimator parameter, report field, reproducibility
END

TASK 3
BEGIN
  CONSIDER: if not features, raise clear ValueError
END

TASK 4
BEGIN
  CONSIDER: validation rows influence fitted preprocessing
END

TASK 5
BEGIN
  CONSIDER: list pipeline.named_steps, json.dumps, stable key name
END
```

## 🔗 Resources

- [Python 3.14 documentation: data structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [scikit-learn user guide: Pipelines and composite estimators](https://scikit-learn.org/stable/modules/compose.html)
- [scikit-learn API reference: Pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.Pipeline.html)
- [scikit-learn user guide: Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html)

## 🧭 Takeaways

- Pipelines make ML preparation repeatable.
- Preprocessing should fit on training data, not the entire dataset.
- A reviewable workflow records steps, settings, and validation boundaries.
- Privacy and leakage concerns start before the estimator is trained.

