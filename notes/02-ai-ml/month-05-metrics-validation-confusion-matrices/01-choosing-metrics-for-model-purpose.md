# Choosing Metrics For Model Purpose

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain model metrics in everyday language.
- Choose different metrics for classification and regression problems.
- Identify when accuracy is misleading.
- Connect metric choice to real business or safety consequences.
- Build a small evaluation summary with scikit-learn metrics.

## 🧠 Layman Explanation

A metric is a scoreboard. The dangerous part is that the scoreboard can reward the wrong behavior. If a hospital triage model is judged only by "how often it is right," it may look good while missing rare urgent cases.

> Key mental model: a metric is not the truth; it is the question you chose to ask the model.

For classification, the model chooses categories. For regression, it predicts numbers. Those two jobs need different scoreboards because their mistakes mean different things.

## 🌍 Why This Matters

Professional ML work is mostly decision support. A model that predicts "low risk" for every customer might have high accuracy if almost everyone is low risk. That does not make it useful. Teams need metrics that match the outcome they care about: catching fraud, reducing missed urgent tickets, estimating delivery time, or forecasting inventory.

Security and privacy matter here too. An evaluation report should summarize behavior without exposing raw customer text, secret identifiers, or sensitive labels.

## 📚 Concept Walkthrough

| Metric | Plain Meaning | Useful When | Watch Out |
|---|---|---|---|
| Accuracy | Fraction of predictions that are correct | Classes are balanced and mistakes cost about the same | Can hide rare-class failure |
| Precision | Of predicted positives, how many were truly positive | False alarms are expensive | Can ignore missed positives |
| Recall | Of actual positives, how many were caught | Missed positives are expensive | Can create more false alarms |
| F1 score | Balance between precision and recall | You need one compact comparison score | Still hides business cost |
| MAE | Average absolute numeric error | Regression errors are easy to explain | Treats all error sizes linearly |
| RMSE | Square-rooted average squared error | Large numeric errors should hurt more | More sensitive to outliers |

## 💻 Code Example

```python
from __future__ import annotations

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    precision_score,
    recall_score,
    root_mean_squared_error,
)


def classification_metric_summary(y_true: list[int], y_pred: list[int]) -> dict[str, float]:
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
    }


def regression_metric_summary(y_true: list[float], y_pred: list[float]) -> dict[str, float]:
    return {
        "mae": mean_absolute_error(y_true, y_pred),
        "rmse": root_mean_squared_error(y_true, y_pred),
    }


ticket_truth = [0, 0, 0, 1, 1, 1]
ticket_predictions = [0, 0, 0, 0, 1, 1]
print(classification_metric_summary(ticket_truth, ticket_predictions))

delivery_truth = [2.0, 4.0, 5.0, 9.0]
delivery_predictions = [2.5, 3.0, 7.0, 8.0]
print(regression_metric_summary(delivery_truth, delivery_predictions))
```

The classification example uses `zero_division=0` so a beginner evaluation script does not crash when a model predicts no positive cases. In a real report, you must still explain that the model failed to predict a class.

## ⚠️ Common Mistakes

- Reporting accuracy for an imbalanced dataset without checking recall.
- Choosing a metric after seeing which one makes the model look best.
- Mixing classification metrics with regression problems.
- Reporting many numbers without explaining what decision they support.
- Including raw private examples in a public evaluation artifact.

## 💡 Reminder

Choose the metric before you celebrate the model.

## 🧼 Clean-Code Lens

- Put metric calculation in a small function.
- Name the positive class clearly in the report.
- Keep raw records out of public summaries.
- Return structured data so tests can inspect the evaluation.
- Document why each metric was selected.

## 🧪 Practice Tasks

1. Write a one-paragraph metric policy for a spam classifier.
2. Create a metric summary for a regression model that predicts delivery delay in minutes.
3. Explain why a 95 percent accurate fraud model may still be weak.
4. Add one sentence that warns reviewers about sensitive data in evaluation examples.

## ✅ Knowledge Check

1. What is the difference between precision and recall?
2. Why can accuracy be misleading on rare-event data?
3. Which metric is easier to explain to nontechnical stakeholders: MAE or RMSE?
4. What does `zero_division=0` protect against in a beginner metric script?
5. Why should metric choice be documented before model comparison?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: false positives, false negatives, positive class, cost
END

TASK 2
BEGIN
  CONSIDER: numeric target, MAE, RMSE, units
END

TASK 3
BEGIN
  CONSIDER: class imbalance, rare positives, baseline comparison
END

TASK 4
BEGIN
  CONSIDER: anonymized examples, aggregate counts, privacy boundary
END
```

## 🔗 Resources

- [Python 3.14 documentation: Data Structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [scikit-learn user guide: Metrics and scoring](https://scikit-learn.org/stable/modules/model_evaluation.html)
- [scikit-learn API: precision_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_score.html)
- [scikit-learn API: root_mean_squared_error](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.root_mean_squared_error.html)

## 🧭 Takeaways

- Metrics are design decisions, not decorations.
- Accuracy is useful only when the problem shape makes it useful.
- Classification and regression need different evidence.
- A professional report explains what each score means for the real decision.

