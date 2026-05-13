# Model Reports, Reproducibility, And Safe Artifacts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Create a small JSON report for a model experiment.
- Record features, target, metrics, split settings, and assumptions.
- Explain why reproducibility matters in ML work.
- Identify privacy and security risks in model artifacts.
- Avoid unsafe habits around loading untrusted serialized models.

## 🧠 Layman Explanation

A model report is the receipt for an experiment. It tells another developer what data you used, what model you trained, what score it achieved, and what risks still exist.

> Key mental model: if a teammate cannot reproduce or challenge your model, the model is not professionally documented.

The model object itself is not the only artifact. The report, feature list, metric values, limitations, and excluded fields are just as important for review.

## 🌍 Why This Matters

Teams need to audit model behavior. A future bug, privacy complaint, deployment failure, or business question may require answering: which features were used, which rows trained the model, what score was reported, and what warnings were known?

Reproducibility also protects learners from accidental notebook magic. A clear report turns an experiment into portfolio evidence.

## 📚 Concept Walkthrough

| Artifact | What It Contains | Risk If Missing |
|---|---|---|
| Feature list | Exact inputs used by the model | Reviewers cannot detect leakage |
| Target name | What the model predicts | Goal becomes ambiguous |
| Split settings | `random_state`, validation size, stratification | Scores cannot be reproduced |
| Metrics | Baseline and model scores | Performance claim lacks evidence |
| Risk notes | Privacy, leakage, bias, limits | Model appears safer than it is |
| Model file | Serialized trained object | Dangerous if loaded from untrusted sources |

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


def build_report(output_path: Path) -> dict[str, object]:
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

    x_train, x_valid, y_train, y_valid = train_test_split(
        features,
        labels,
        test_size=0.25,
        random_state=42,
        stratify=labels,
    )

    baseline = DummyClassifier(strategy="most_frequent")
    baseline.fit(x_train, y_train)

    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1_000))
    model.fit(x_train, y_train)

    report: dict[str, object] = {
        "model_family": "LogisticRegression with StandardScaler pipeline",
        "target": TARGET_NAME,
        "feature_names": FEATURE_NAMES,
        "excluded_fields": ["ticket_id", "customer_email", "resolution_minutes"],
        "split": {
            "validation_size": 0.25,
            "random_state": 42,
            "stratified": True,
        },
        "metrics": {
            "baseline_accuracy": accuracy_score(y_valid, baseline.predict(x_valid)),
            "model_accuracy": accuracy_score(y_valid, model.predict(x_valid)),
        },
        "risk_notes": [
            "Teaching dataset is too small for production claims.",
            "Identifiers and post-resolution fields are excluded from features.",
            "Serialized models must only be loaded from trusted build artifacts.",
        ],
    }

    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


created = build_report(Path("model-report.json"))
print(json.dumps(created, indent=2))
```

This lesson saves a report, not a trained model file. Later professional workflows may use model serialization, but learners should first understand that untrusted serialized artifacts can be unsafe to load and hard to audit.

## 🔐 Artifact Safety

| Practice | Safer Habit |
|---|---|
| Downloading a random model file and loading it | Use trusted build artifacts only |
| Saving only a model object | Save a report with features, metrics, and risks |
| Hiding excluded fields | List fields rejected for privacy or leakage |
| Reporting one model score | Report baseline and model score together |
| Forgetting package versions | Record important dependency versions in larger projects |

## ⚠️ Common Mistakes

- Saving a model score without saying which data split created it.
- Forgetting to record feature names and excluded fields.
- Loading model artifacts from unreviewed emails, chats, or downloads.
- Treating a report as marketing instead of evidence.
- Omitting known weaknesses because they make the project look less impressive.

## 💡 Reminder

A model report should make your work easier to reproduce and easier to criticize.

## 🧼 Clean-Code Lens

- Build reports with dictionaries that serialize cleanly to JSON.
- Use explicit metric names.
- Keep risk notes specific and plain.
- Write artifacts with UTF-8 encoding.
- Separate reporting from model training when projects grow.

## 🧪 Practice Tasks

1. Add `created_by` and `created_for` fields to the report.
2. Add `validation_rows` and `training_rows` to the split section.
3. Add a risk note about class imbalance.
4. Add a field named `approval_status` with the value `"learning-only"`.
5. Write a paragraph explaining why untrusted model files are risky.

## ✅ Knowledge Check

1. Why is a model report useful even if the model is not deployed?
2. What split settings should a beginner report record?
3. Why should excluded fields appear in the report?
4. Why is loading an untrusted serialized model artifact dangerous?
5. What makes a risk note useful instead of vague?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: report metadata, owner, purpose
END

TASK 2
BEGIN
  CONSIDER: len x_train, len x_valid, split section
END

TASK 3
BEGIN
  CONSIDER: label counts, accuracy weakness, future metric review
END

TASK 4
BEGIN
  CONSIDER: explicit status, not production approved, report field
END

TASK 5
BEGIN
  CONSIDER: trusted source, code execution risk, supply chain, audit
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [scikit-learn model persistence guide](https://scikit-learn.org/stable/model_persistence.html)
- [scikit-learn `accuracy_score`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.accuracy_score.html)
- [scikit-learn estimator API glossary](https://scikit-learn.org/stable/glossary.html#term-estimator)

## 🧭 Takeaways

- Model reports are professional evidence.
- Reproducibility depends on split settings, feature lists, and metrics.
- Excluded fields are part of the model story.
- Model artifacts need supply-chain and trust boundaries.

