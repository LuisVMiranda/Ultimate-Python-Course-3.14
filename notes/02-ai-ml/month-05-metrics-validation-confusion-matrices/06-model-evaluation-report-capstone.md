# Model Evaluation Report Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Assemble a complete model evaluation report.
- Combine metric summaries, confusion matrices, threshold policy, and limitations.
- Export report evidence as JSON.
- Write a recommendation that is honest about release readiness.
- Review an evaluation artifact for privacy, leakage, and reproducibility.

## 🧠 Layman Explanation

A model evaluation report is the model's job interview. It should not say, "Trust me, I am smart." It should show what the model was asked to do, how it was tested, what it got wrong, and whether it is ready for the next step.

> Key mental model: an evaluation report turns model behavior into a decision someone can review.

The capstone is not about chasing the highest possible score. It is about making the evidence understandable and safe.

## 🌍 Why This Matters

Portfolio ML projects often stop at "I trained a model." Professional projects continue into evaluation, risk, limitations, and handoff. A hiring reviewer should see that you can protect validation boundaries, explain metrics, inspect mistakes, and avoid overstating what the model can do.

Because model reports can leak sensitive information, this capstone uses aggregate values and sanitized notes. Do not publish raw customer data, private labels, secrets, or internal identifiers.

## 📚 Concept Walkthrough

| Report Section | Purpose | Evidence |
|---|---|---|
| Problem statement | Defines the decision | Positive class and intended use |
| Validation method | Explains how the score was earned | Split policy or cross-validation |
| Metrics | Shows model behavior | Accuracy, precision, recall, F1 |
| Confusion matrix | Shows mistake shape | Counts by actual and predicted class |
| Threshold policy | Explains score-to-decision rule | Chosen threshold and cost rationale |
| Limitations | Prevents overclaiming | Weak segments and missing evidence |
| Recommendation | Drives action | Release, revise, collect data, or stop |

## 💻 Code Example

```python
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score


@dataclass(frozen=True)
class EvaluationReport:
    project_name: str
    positive_class: str
    validation_method: str
    threshold: float
    metrics: dict[str, float]
    confusion_matrix: list[list[int]]
    limitations: list[str]
    recommendation: str


def build_report(
    y_true: list[int],
    positive_probabilities: list[float],
    threshold: float,
) -> EvaluationReport:
    predictions = [1 if probability >= threshold else 0 for probability in positive_probabilities]
    metrics = {
        "accuracy": accuracy_score(y_true, predictions),
        "precision": precision_score(y_true, predictions, zero_division=0),
        "recall": recall_score(y_true, predictions, zero_division=0),
        "f1": f1_score(y_true, predictions, zero_division=0),
    }
    matrix = confusion_matrix(y_true, predictions, labels=[0, 1]).tolist()

    return EvaluationReport(
        project_name="Support triage urgency classifier",
        positive_class="urgent",
        validation_method="held-out validation set with frozen threshold candidates",
        threshold=threshold,
        metrics=metrics,
        confusion_matrix=matrix,
        limitations=[
            "Small validation sample; collect more examples before production use.",
            "Report uses aggregate evidence only; raw ticket text remains private.",
        ],
        recommendation="revise_before_release",
    )


def save_report(report: EvaluationReport, path: Path) -> None:
    path.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")


truth = [0, 0, 1, 1, 1, 0, 1, 0]
probabilities = [0.10, 0.35, 0.42, 0.80, 0.66, 0.55, 0.30, 0.20]
evaluation_report = build_report(truth, probabilities, threshold=0.40)
save_report(evaluation_report, Path("evaluation-report.json"))
print(evaluation_report)
```

This capstone writes JSON because structured output is easy to review, test, and compare between model versions. A separate human-facing Markdown summary can quote selected aggregate values from the JSON.

## ⚠️ Common Mistakes

- Reporting scores without explaining the validation method.
- Hiding the threshold even though it affects predictions.
- Publishing a model as ready when limitations say otherwise.
- Saving private examples inside a portfolio report.
- Forgetting to include the baseline comparison from earlier work.

## 💡 Reminder

A strong evaluation report can recommend "not ready yet" and still be excellent work.

## 🧼 Clean-Code Lens

- Use a dataclass for the report shape.
- Export JSON with stable key names.
- Keep report generation separate from model fitting.
- Store limitations as explicit text, not hidden comments.
- Make the recommendation easy to search and compare over time.

## 🧪 Practice Tasks

1. Add a `baseline_metrics` field to the report design.
2. Add a `segment_notes` field with safe aggregate findings.
3. Write a Markdown executive summary from the JSON report without raw records.
4. Add a quality gate that blocks `recommendation="release"` when recall is below a chosen minimum.

## ✅ Knowledge Check

1. Why should an evaluation report include the validation method?
2. What does the confusion matrix add beyond F1 score?
3. Why is JSON useful for report evidence?
4. Why can "revise before release" be a professional recommendation?
5. What private information should stay out of a public portfolio report?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dummy model, same validation data, same metrics
END

TASK 2
BEGIN
  CONSIDER: segment name, support, error rate, limitation
END

TASK 3
BEGIN
  CONSIDER: aggregate scores, method, recommendation, no raw text
END

TASK 4
BEGIN
  CONSIDER: recall threshold, policy check, blocked release
END
```

## 🔗 Resources

- [Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [scikit-learn user guide: Metrics and scoring](https://scikit-learn.org/stable/modules/model_evaluation.html)

## 🧭 Takeaways

- Evaluation reports connect scores to decisions.
- Thresholds, limitations, and validation policy belong in the artifact.
- Public portfolio reports should use aggregate evidence.
- The capstone is successful when a reviewer can understand the model's readiness and risks.

