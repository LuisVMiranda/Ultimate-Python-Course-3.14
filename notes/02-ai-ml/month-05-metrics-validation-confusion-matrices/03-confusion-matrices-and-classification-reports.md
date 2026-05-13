# Confusion Matrices And Classification Reports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a confusion matrix in everyday language.
- Read true positives, false positives, false negatives, and true negatives.
- Generate a classification report with scikit-learn.
- Preserve label order so reports are readable.
- Convert evaluation output into structured report data.

## 🧠 Layman Explanation

A confusion matrix is a mistake map. It shows where the model guessed each class and what the correct class actually was.

> Key mental model: a confusion matrix tells you the shape of the mistakes, not just the number of mistakes.

If a support-triage model confuses "billing" with "technical support," the fix may be different than if it confuses "urgent" with "normal." The matrix points the reviewer toward the failure mode.

## 🌍 Why This Matters

Classification reports help teams avoid vague claims like "the model is good." They show precision, recall, F1, and support for each class. Support matters because a perfect score on a class with two examples is weaker evidence than a strong score on a class with hundreds of examples.

Confusion matrices can expose biased or risky behavior, but they can also reveal sensitive categories. Public reports should use approved class names and aggregate counts.

## 📚 Concept Walkthrough

| Term | Plain Meaning | Example Question |
|---|---|---|
| True positive | Model said yes, truth was yes | Did it catch the urgent ticket? |
| False positive | Model said yes, truth was no | Did it raise a false alarm? |
| False negative | Model said no, truth was yes | Did it miss the urgent ticket? |
| True negative | Model said no, truth was no | Did it correctly ignore normal work? |
| Support | Number of true examples for a class | Was the class well represented? |

## 💻 Code Example

```python
from __future__ import annotations

from sklearn.metrics import classification_report, confusion_matrix


def build_classification_evidence(
    y_true: list[str],
    y_pred: list[str],
    labels: list[str],
) -> dict[str, object]:
    matrix = confusion_matrix(y_true, y_pred, labels=labels)
    report = classification_report(
        y_true,
        y_pred,
        labels=labels,
        output_dict=True,
        zero_division=0,
    )
    return {
        "labels": labels,
        "confusion_matrix": matrix.tolist(),
        "macro_f1": report["macro avg"]["f1-score"],
        "weighted_f1": report["weighted avg"]["f1-score"],
        "per_class": {
            label: {
                "precision": report[label]["precision"],
                "recall": report[label]["recall"],
                "f1": report[label]["f1-score"],
                "support": report[label]["support"],
            }
            for label in labels
        },
    }


truth = ["billing", "technical", "urgent", "billing", "urgent", "technical"]
predicted = ["billing", "technical", "technical", "billing", "urgent", "billing"]
print(build_classification_evidence(truth, predicted, ["billing", "technical", "urgent"]))
```

The `labels` list fixes the report order. Without a clear label order, reviewers may misread rows and columns when class names change or when a class is missing from predictions.

## ⚠️ Common Mistakes

- Forgetting that rows and columns have different meanings.
- Reporting only weighted averages when rare classes matter.
- Hiding low-support classes behind a strong overall score.
- Changing label order between reports.
- Showing raw sensitive examples when aggregate counts would be enough.

## 💡 Reminder

Always write down the class order before explaining a confusion matrix.

## 🧼 Clean-Code Lens

- Accept `labels` as an explicit argument.
- Convert NumPy arrays to plain lists before JSON export.
- Keep report-building separate from model training.
- Use approved display labels for public artifacts.
- Explain the worst confusion pair in the written report.

## 🧪 Practice Tasks

1. Draw a 2x2 confusion matrix for an urgent-ticket classifier.
2. Explain the difference between macro F1 and weighted F1.
3. Add a `worst_confusion` note to the evidence dictionary in plain English.
4. Create safe class names for a public report that should not reveal internal queue names.

## ✅ Knowledge Check

1. What does a false negative mean in an urgent-ticket classifier?
2. Why is class support important?
3. Why might macro F1 be lower than weighted F1?
4. What does `output_dict=True` make easier?
5. Why should label order be fixed in the report?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: actual rows, predicted columns, TP, FP, FN, TN
END

TASK 2
BEGIN
  CONSIDER: equal class weight, prevalence weight, rare class
END

TASK 3
BEGIN
  CONSIDER: largest off-diagonal count, label pair, plain-language impact
END

TASK 4
BEGIN
  CONSIDER: approved taxonomy, no private queue names, aggregate labels
END
```

## 🔗 Resources

- [Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [scikit-learn API: confusion_matrix](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.confusion_matrix.html)
- [scikit-learn API: classification_report](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.classification_report.html)
- [scikit-learn user guide: Classification metrics](https://scikit-learn.org/stable/modules/model_evaluation.html#classification-metrics)

## 🧭 Takeaways

- Confusion matrices show the kinds of mistakes a model makes.
- Classification reports summarize per-class behavior.
- Support tells you how much evidence exists for each class.
- Fixed label order prevents avoidable report errors.

