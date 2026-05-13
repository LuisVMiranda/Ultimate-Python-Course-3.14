# Baseline Prediction Model Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small end-to-end baseline modeling workflow.
- Validate feature rows before training.
- Compare a dummy classifier with a logistic regression classifier.
- Produce a JSON report with metrics, features, split settings, and risks.
- Explain what should happen before any real-world deployment.

## 🧠 Layman Explanation

This capstone is your first complete modeling package. You are not trying to build the most powerful model. You are trying to build the first honest model: clean inputs, safe features, baseline comparison, reproducible split, and a report a reviewer can inspect.

> Key mental model: a baseline prediction model is a measured starting line, not a finish line.

You will build on the previous month: cleaned support-ticket rows become model features, and the label says whether a ticket was escalated.

## 🌍 Why This Matters

A portfolio ML project should prove engineering judgment. Employers and teammates want to see that you can separate data preparation from modeling, defend your metric choices, avoid leakage, and communicate limitations. This capstone creates that evidence without pretending a tiny dataset is production-ready.

## 📚 Concept Walkthrough

| Project Piece | Requirement | Professional Reason |
|---|---|---|
| Feature contract | Numeric rows with known feature names | Prevents accidental column drift |
| Label | `was_escalated` boolean | Defines the prediction target |
| Split | Reproducible stratified validation split | Keeps evaluation honest |
| Baseline | Most-frequent dummy classifier | Shows the minimum score to beat |
| Model | Scaled logistic regression pipeline | Practical first classifier |
| Report | JSON metrics and risk notes | Makes the work reviewable |

## 💻 Code Example

```python
import json
from pathlib import Path

from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


FEATURE_NAMES = ["message_words", "account_age_days", "previous_tickets"]
TARGET_NAME = "was_escalated"


def validate_feature_rows(features: list[list[float]]) -> None:
    expected_length = len(FEATURE_NAMES)
    if not features:
        raise ValueError("feature table is empty")
    for row_number, row in enumerate(features, start=1):
        if len(row) != expected_length:
            raise ValueError(f"row {row_number} has the wrong number of features")
        if any(value < 0 for value in row):
            raise ValueError(f"row {row_number} contains a negative feature value")


def build_cleaned_ticket_dataset() -> tuple[list[list[float]], list[bool]]:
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
    validate_feature_rows(features)
    if len(features) != len(labels):
        raise ValueError("feature and label counts do not match")
    return features, labels


def build_baseline_prediction_report(output_path: Path) -> dict[str, object]:
    features, labels = build_cleaned_ticket_dataset()
    x_train, x_valid, y_train, y_valid = train_test_split(
        features,
        labels,
        test_size=0.25,
        random_state=42,
        stratify=labels,
    )

    baseline = DummyClassifier(strategy="most_frequent")
    baseline.fit(x_train, y_train)
    baseline_predictions = baseline.predict(x_valid)

    model = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1_000),
    )
    model.fit(x_train, y_train)
    model_predictions = model.predict(x_valid)

    baseline_accuracy = accuracy_score(y_valid, baseline_predictions)
    model_accuracy = accuracy_score(y_valid, model_predictions)

    report: dict[str, object] = {
        "project": "support-ticket-escalation-baseline",
        "target": TARGET_NAME,
        "feature_names": FEATURE_NAMES,
        "excluded_fields": [
            "ticket_id",
            "customer_email",
            "free_text_message",
            "resolution_minutes",
        ],
        "split": {
            "training_rows": len(x_train),
            "validation_rows": len(x_valid),
            "validation_size": 0.25,
            "random_state": 42,
            "stratified": True,
        },
        "models": {
            "baseline": "DummyClassifier(strategy='most_frequent')",
            "candidate": "StandardScaler + LogisticRegression(max_iter=1000)",
        },
        "metrics": {
            "baseline_accuracy": baseline_accuracy,
            "candidate_accuracy": model_accuracy,
            "accuracy_lift": model_accuracy - baseline_accuracy,
        },
        "risk_notes": [
            "Dataset is intentionally small and learning-only.",
            "Free text and identifiers are excluded to reduce privacy and memorization risk.",
            "Accuracy alone is not enough for approval when false positives and false negatives have different costs.",
            "A larger project should add confusion matrices, cross-validation, versioned data, and independent test data.",
        ],
    }

    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


report = build_baseline_prediction_report(Path("baseline-model-report.json"))
print(json.dumps(report, indent=2))
```

This capstone intentionally saves a report rather than a deployable service. Deployment comes later, after metrics, validation design, privacy review, monitoring, and failure policies are stronger.

## 📝 Capstone Report Outline

| Section | What To Include |
|---|---|
| Problem | What decision the model supports |
| Data source | Where the cleaned feature table came from |
| Feature contract | Feature names, timing, and excluded fields |
| Split policy | Validation size, stratification, random state |
| Baseline | Dummy model and score |
| Candidate | Real estimator and score |
| Risks | Privacy, leakage, bias, metric limits, small data |
| Next step | What evidence is needed before production |

## ⚠️ Common Mistakes

- Calling the candidate model "good" without comparing it to the baseline.
- Keeping private text or customer identifiers as features.
- Forgetting to validate row shape before training.
- Reporting only the better score and hiding the baseline.
- Treating this capstone as deployment-ready.

## 💡 Reminder

A professional capstone is honest about what the model proves and what it does not prove.

## 🧼 Clean-Code Lens

- Keep validation, data construction, modeling, and reporting in separate functions.
- Raise clear errors for broken feature rows.
- Store feature names in one constant.
- Use a deterministic split for repeatable portfolio results.
- Keep risk notes in the saved artifact, not only in your memory.

## 🧪 Practice Tasks

1. Add `priority_score` as a fourth feature and update validation.
2. Add class counts for training and validation labels to the report.
3. Add a note explaining the cost of a false negative escalation prediction.
4. Change the candidate model to a tree-based classifier and compare accuracy.
5. Write a README paragraph explaining why this is a baseline, not a production model.

## ✅ Knowledge Check

1. What makes this capstone an end-to-end modeling workflow?
2. Why are `ticket_id`, `customer_email`, and free text excluded?
3. What does `accuracy_lift` compare?
4. Why does the report mention metric limits?
5. What evidence would be needed before deployment?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: FEATURE_NAMES, row length, nonnegative values, feature timing
END

TASK 2
BEGIN
  CONSIDER: count True and False, training section, validation section
END

TASK 3
BEGIN
  CONSIDER: missed urgent case, customer harm, SLA risk, human review
END

TASK 4
BEGIN
  CONSIDER: DecisionTreeClassifier or RandomForestClassifier, random_state, compare baseline
END

TASK 5
BEGIN
  CONSIDER: small data, limited metric, no monitoring, no independent test set
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [scikit-learn Getting Started](https://scikit-learn.org/stable/getting_started.html)
- [scikit-learn `DummyClassifier`](https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyClassifier.html)
- [scikit-learn `LogisticRegression`](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html)
- [scikit-learn `accuracy_score`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.accuracy_score.html)

## 🧭 Takeaways

- A baseline prediction model is a starting point for measurement.
- Feature contracts and excluded fields are part of modeling quality.
- Baseline comparison makes model claims more honest.
- Reports turn modeling work into reviewable portfolio evidence.

