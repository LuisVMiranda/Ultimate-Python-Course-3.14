# Retrainable ML Pipeline Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Assemble a retrainable scikit-learn pipeline.
- Validate a mixed-feature support-ticket dataset.
- Train, evaluate, and report a pipeline in one controlled workflow.
- Export a JSON report with reproducibility and risk evidence.
- Explain why the capstone is portfolio-ready but not production-ready.

## 🧠 Layman Explanation

This capstone is a small model factory. Raw approved rows go in. The workflow checks the contract, splits the data, preprocesses features, trains the model, evaluates it, and writes a report. If the data changes later, you can rerun the same factory and compare the new evidence.

> Key mental model: a retrainable pipeline makes model updates reviewable instead of mysterious.

The goal is not to deploy a support-ticket classifier. The goal is to prove that you can build a repeatable ML workflow with sane boundaries.

## 🌍 Why This Matters

Employers and teammates need more than a notebook screenshot. They need to see data contracts, preprocessing decisions, metrics, limitations, and safety thinking. This capstone produces a clear artifact that says what happened, what was measured, and what still needs review.

Because support tickets can contain sensitive information, this project uses small structured features and aggregate reporting. Do not publish raw messages, customer identifiers, secrets, or internal ticket IDs.

## 📚 Concept Walkthrough

| Capstone Piece | Requirement | Review Question |
|---|---|---|
| Feature contract | Numeric and categorical feature lists | Are private fields excluded? |
| Validation | Required columns and value checks | Does broken data fail early? |
| Pipeline | Preprocessing plus estimator | Are transformations fit inside training? |
| Evaluation | Held-out validation metrics | Is the score honestly measured? |
| Report | JSON evidence and risk notes | Can another person review the run? |

The capstone uses a tiny learning dataset, so its metrics are not business evidence. The professional value is the workflow shape.

## 💻 Code Example

```python
import json
from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


NUMERIC_FEATURES = ["message_words", "account_age_days", "previous_tickets"]
CATEGORICAL_FEATURES = ["plan", "channel"]
TARGET = "was_escalated"


@dataclass(frozen=True)
class TrainingSettings:
    project: str
    data_version: str
    pipeline_version: str
    random_state: int
    validation_size: float


def build_ticket_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"message_words": 80, "account_age_days": 120, "previous_tickets": 1, "plan": "basic", "channel": "email", TARGET: 0},
            {"message_words": 240, "account_age_days": 14, "previous_tickets": 6, "plan": "enterprise", "channel": "chat", TARGET: 1},
            {"message_words": 35, "account_age_days": 460, "previous_tickets": 0, "plan": "basic", "channel": "email", TARGET: 0},
            {"message_words": 120, "account_age_days": 90, "previous_tickets": 4, "plan": "pro", "channel": "phone", TARGET: 1},
            {"message_words": 70, "account_age_days": 300, "previous_tickets": 1, "plan": "pro", "channel": "email", TARGET: 0},
            {"message_words": 180, "account_age_days": 20, "previous_tickets": 5, "plan": "enterprise", "channel": "chat", TARGET: 1},
            {"message_words": 55, "account_age_days": 800, "previous_tickets": 0, "plan": "basic", "channel": "email", TARGET: 0},
            {"message_words": 145, "account_age_days": 45, "previous_tickets": 3, "plan": "pro", "channel": "phone", TARGET: 1},
            {"message_words": 90, "account_age_days": 210, "previous_tickets": 2, "plan": "basic", "channel": "chat", TARGET: 0},
            {"message_words": 260, "account_age_days": 10, "previous_tickets": 7, "plan": "enterprise", "channel": "phone", TARGET: 1},
            {"message_words": 40, "account_age_days": 600, "previous_tickets": 0, "plan": "basic", "channel": "email", TARGET: 0},
            {"message_words": 160, "account_age_days": 30, "previous_tickets": 4, "plan": "enterprise", "channel": "chat", TARGET: 1},
        ]
    )


def validate_frame(frame: pd.DataFrame) -> None:
    required = set(NUMERIC_FEATURES + CATEGORICAL_FEATURES + [TARGET])
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"missing required columns: {sorted(missing)}")
    if frame.empty:
        raise ValueError("training frame is empty")
    for column in NUMERIC_FEATURES:
        if (frame[column] < 0).any():
            raise ValueError(f"{column} must be nonnegative")
    if frame[TARGET].isna().any():
        raise ValueError("target labels must not be missing")


def build_pipeline() -> Pipeline:
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", numeric_pipeline, NUMERIC_FEATURES),
            ("categorical", categorical_pipeline, CATEGORICAL_FEATURES),
        ]
    )
    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", LogisticRegression(max_iter=1_000)),
        ]
    )


def train_and_report(settings: TrainingSettings, output_path: Path) -> dict[str, object]:
    frame = build_ticket_frame()
    validate_frame(frame)

    features = frame[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    labels = frame[TARGET]
    x_train, x_valid, y_train, y_valid = train_test_split(
        features,
        labels,
        test_size=settings.validation_size,
        random_state=settings.random_state,
        stratify=labels,
    )

    pipeline = build_pipeline()
    pipeline.fit(x_train, y_train)
    predictions = pipeline.predict(x_valid)

    report: dict[str, object] = {
        "settings": asdict(settings),
        "features": {
            "numeric": NUMERIC_FEATURES,
            "categorical": CATEGORICAL_FEATURES,
            "excluded": ["ticket_id", "customer_email", "free_text_message"],
        },
        "split": {
            "training_rows": len(x_train),
            "validation_rows": len(x_valid),
            "stratified": True,
        },
        "metrics": {
            "accuracy": accuracy_score(y_valid, predictions),
            "precision": precision_score(y_valid, predictions, zero_division=0),
            "recall": recall_score(y_valid, predictions, zero_division=0),
            "f1": f1_score(y_valid, predictions, zero_division=0),
        },
        "pipeline_steps": list(pipeline.named_steps),
        "artifact_policy": "Publish this JSON report, not raw private rows or untrusted serialized model files.",
        "risk_notes": [
            "Learning dataset is too small for production claims.",
            "Support-ticket text and identifiers stay excluded from public artifacts.",
            "Model persistence would require version locks, access control, and trusted loading.",
        ],
        "recommendation": "portfolio_review_ready_not_production_ready",
    }
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


settings = TrainingSettings(
    project="support-ticket-retrainable-pipeline",
    data_version="support-tickets-learning-v1",
    pipeline_version="0.1.0",
    random_state=42,
    validation_size=0.25,
)
training_report = train_and_report(settings, Path("training-report.json"))
print(json.dumps(training_report, indent=2))
```

This capstone deliberately exports a report instead of saving a model file. Model persistence is a later deployment concern and must be handled only in a trusted environment.

## 📝 Capstone Report Outline

| Section | What To Include |
|---|---|
| Settings | Project, data version, pipeline version, random state |
| Features | Numeric, categorical, excluded fields |
| Split | Training rows, validation rows, stratification |
| Metrics | Accuracy, precision, recall, F1 |
| Pipeline | Named steps and preprocessing summary |
| Risks | Data size, privacy, persistence, deployment gaps |
| Recommendation | Portfolio-ready, revise, collect data, or stop |

## ⚠️ Common Mistakes

- Saving a model file without documenting load risks.
- Reporting only the F1 score and omitting feature contract details.
- Treating a tiny validation set as production proof.
- Letting raw text or identifiers leak into report examples.
- Forgetting to rerun validation checks before retraining.

## 💡 Reminder

A retrainable pipeline is successful when a reviewer can rerun it, inspect it, and understand its limits.

## 🧼 Clean-Code Lens

- Keep settings in a dataclass.
- Keep validation, pipeline construction, and reporting as separate functions.
- Use named feature lists and excluded-field lists.
- Write stable JSON evidence.
- Make the release recommendation honest and searchable.

## 🧪 Practice Tasks

1. Add `data_row_count` and `label_distribution` to the report.
2. Add a test that rejects a missing categorical column.
3. Add a `minimum_recall_for_release` policy field.
4. Add an unknown `channel` value to a prediction sample and confirm the pipeline handles it.
5. Write a README paragraph explaining why this capstone is not deployment-ready.

## ✅ Knowledge Check

1. What makes this capstone retrainable?
2. Why does the report list excluded fields?
3. Why should validation happen before splitting and fitting?
4. Why is publishing JSON evidence safer than publishing a model artifact?
5. What would need to improve before production deployment?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: len(frame), value_counts, convert keys for JSON
END

TASK 2
BEGIN
  CONSIDER: drop channel, validate_frame, assert ValueError
END

TASK 3
BEGIN
  CONSIDER: report policy, recall metric, recommendation gate
END

TASK 4
BEGIN
  CONSIDER: fitted pipeline, handle_unknown ignore, prediction smoke test
END

TASK 5
BEGIN
  CONSIDER: small data, no monitoring, no model registry, privacy review
END
```

## 🔗 Resources

- [Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [scikit-learn user guide: Pipelines and composite estimators](https://scikit-learn.org/stable/modules/compose.html)
- [scikit-learn user guide: Model persistence](https://scikit-learn.org/stable/model_persistence.html)

## 🧭 Takeaways

- Retrainable ML work combines contracts, pipelines, metrics, and reports.
- Preprocessing belongs inside the fitted workflow.
- Public portfolio artifacts should avoid private rows and unsafe serialized files.
- A strong capstone can be review-ready while still saying "not production-ready."

