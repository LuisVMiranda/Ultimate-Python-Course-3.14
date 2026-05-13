# Pipeline Tests And Artifact Safety

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why ML pipelines need tests.
- Write small checks for feature contracts and prediction behavior.
- Describe risks of serialized model artifacts.
- Keep public portfolio artifacts privacy-aware.
- Review a pipeline for reliability before sharing it.

## 🧠 Layman Explanation

A model pipeline is still software. If a normal program needs tests, a pipeline that makes predictions from data needs tests too. Tests do not prove the model is perfect, but they catch broken inputs, missing columns, wrong output shapes, and obvious regression mistakes.

> Key mental model: ML tests protect the workflow around the model, not just the final score.

Artifact safety means thinking carefully about saved files. A model file can be large, environment-specific, or unsafe to load if it came from an untrusted source.

## 🌍 Why This Matters

Professional ML code often fails at the edges: a column disappears, a category changes, a report omits the split policy, or someone loads a serialized artifact from an unsafe place. Good teams add tests and artifact rules before they trust retraining.

For a public portfolio, a JSON report is usually safer to publish than a pickled model. It shows what you did without encouraging strangers to execute serialized code from your repository.

## 📚 Concept Walkthrough

| Test Or Safety Check | Purpose | Example |
|---|---|---|
| Schema test | Required columns exist | Reject missing `channel` |
| Value test | Inputs are plausible | Reject negative counts |
| Prediction smoke test | Pipeline can predict | Output count equals input count |
| Report test | Evidence is complete | Metrics and split settings exist |
| Artifact safety review | Avoid unsafe sharing | Prefer JSON report for public proof |

Serialized models can be useful inside a controlled environment, but they should not be treated as harmless documents. Loading untrusted serialized files is a security risk.

## 💻 Code Example

```python
import unittest

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


NUMERIC_FEATURES = ["message_words", "account_age_days", "previous_tickets"]
CATEGORICAL_FEATURES = ["plan", "channel"]
TARGET = "was_escalated"


def build_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"message_words": 80, "account_age_days": 120, "previous_tickets": 1, "plan": "basic", "channel": "email", TARGET: 0},
            {"message_words": 240, "account_age_days": 14, "previous_tickets": 6, "plan": "enterprise", "channel": "chat", TARGET: 1},
            {"message_words": 35, "account_age_days": 460, "previous_tickets": 0, "plan": "basic", "channel": "email", TARGET: 0},
            {"message_words": 120, "account_age_days": 90, "previous_tickets": 4, "plan": "pro", "channel": "phone", TARGET: 1},
        ]
    )


def validate_frame(frame: pd.DataFrame) -> None:
    required = set(NUMERIC_FEATURES + CATEGORICAL_FEATURES + [TARGET])
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    if (frame["previous_tickets"] < 0).any():
        raise ValueError("previous_tickets must be nonnegative")


def build_pipeline() -> Pipeline:
    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), NUMERIC_FEATURES),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )
    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", LogisticRegression(max_iter=1_000)),
        ]
    )


class PipelineWorkflowTests(unittest.TestCase):
    def test_validation_rejects_missing_columns(self) -> None:
        frame = build_frame().drop(columns=["channel"])
        with self.assertRaises(ValueError):
            validate_frame(frame)

    def test_pipeline_predicts_one_output_per_row(self) -> None:
        frame = build_frame()
        validate_frame(frame)
        features = frame[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
        labels = frame[TARGET]

        pipeline = build_pipeline()
        pipeline.fit(features, labels)
        predictions = pipeline.predict(features.head(2))

        self.assertEqual(len(predictions), 2)


if __name__ == "__main__":
    unittest.main()
```

This test suite is small, but it teaches the right habit: validate inputs and smoke-test the fitted workflow before trusting report output.

## ⚠️ Common Mistakes

- Testing only the metric and not the input contract.
- Loading model artifacts from untrusted sources.
- Publishing private training rows to prove the model works.
- Assuming a saved model will load under every future package version.
- Forgetting to test that prediction outputs match the number of input rows.

## 💡 Reminder

Treat model artifacts as executable-adjacent files, not neutral screenshots.

## 🧼 Clean-Code Lens

- Keep validation functions small and testable.
- Test the smallest useful workflow before expanding.
- Prefer aggregate reports for public evidence.
- Document environment assumptions near artifact instructions.
- Never load serialized model files from unknown sources.

## 🧪 Practice Tasks

1. Add a test that rejects negative `message_words`.
2. Add a test that verifies `handle_unknown="ignore"` accepts a new channel.
3. Add a report test that requires `data_version`.
4. Write an artifact policy for a portfolio README.
5. Explain when a team might save a model artifact despite the risks.

## ✅ Knowledge Check

1. What does a schema test protect against?
2. Why is a prediction smoke test useful?
3. Why are serialized model files risky when untrusted?
4. Why is a JSON report often better for a public portfolio?
5. What should artifact instructions say about package versions?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: frame column, negative value, ValueError
END

TASK 2
BEGIN
  CONSIDER: fit known categories, predict new category, no crash
END

TASK 3
BEGIN
  CONSIDER: report dict, required key, assertion
END

TASK 4
BEGIN
  CONSIDER: publish JSON, do not publish private rows, no untrusted loading
END

TASK 5
BEGIN
  CONSIDER: controlled environment, deployment, version lock, access control
END
```

## 🔗 Resources

- [Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 documentation: pickle security note](https://docs.python.org/3.14/library/pickle.html)
- [scikit-learn user guide: Model persistence](https://scikit-learn.org/stable/model_persistence.html)
- [scikit-learn user guide: Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html)

## 🧭 Takeaways

- Pipelines need tests around schema, values, prediction shape, and reports.
- Serialized model artifacts have security and compatibility risks.
- Public evidence should avoid raw private data and unsafe loading instructions.
- Testing supports trust, but it does not replace evaluation or review.

