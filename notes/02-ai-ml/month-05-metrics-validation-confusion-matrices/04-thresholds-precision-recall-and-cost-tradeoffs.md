# Thresholds, Precision, Recall, And Cost Tradeoffs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a classification threshold in plain language.
- Show how thresholds change precision and recall.
- Connect false-positive and false-negative costs to model decisions.
- Choose a threshold with a documented policy.
- Avoid pretending one threshold is correct for every use case.

## 🧠 Layman Explanation

Some classifiers produce probabilities. A threshold is the line where you turn a probability into a decision. If the urgent-ticket probability is at least `0.50`, you might mark the ticket urgent. If missing urgent tickets is dangerous, you may lower the threshold.

> Key mental model: a threshold is a policy decision built on top of a model score.

Changing the threshold does not retrain the model. It changes how cautious or aggressive the decision rule is.

## 🌍 Why This Matters

Real systems have uneven costs. A false fraud alert may annoy a customer. A missed fraud case may lose money. A false urgent-ticket alert may create extra work. A missed urgent ticket may break a service-level agreement. The right threshold depends on these costs and on what humans will do after the model flags something.

Threshold reports must avoid manipulating results after the fact. Decide the candidate thresholds and cost assumptions before choosing the final policy.

## 📚 Concept Walkthrough

| Threshold Choice | Likely Effect | Useful When | Risk |
|---|---|---|---|
| Lower threshold | More positive predictions | Missing positives is expensive | More false alarms |
| Higher threshold | Fewer positive predictions | False alarms are expensive | More missed positives |
| Default `0.50` | Simple starting point | Costs are unknown or balanced | Often unjustified |
| Cost-based threshold | Tied to operational impact | Reviewers know FP/FN costs | Cost assumptions may be wrong |

## 💻 Code Example

```python
from __future__ import annotations

from sklearn.metrics import precision_score, recall_score


def predictions_at_threshold(probabilities: list[float], threshold: float) -> list[int]:
    return [1 if probability >= threshold else 0 for probability in probabilities]


def threshold_report(
    y_true: list[int],
    positive_probabilities: list[float],
    thresholds: list[float],
    false_positive_cost: int,
    false_negative_cost: int,
) -> list[dict[str, float]]:
    rows: list[dict[str, float]] = []
    for threshold in thresholds:
        predictions = predictions_at_threshold(positive_probabilities, threshold)
        false_positives = sum(
            1 for truth, prediction in zip(y_true, predictions) if truth == 0 and prediction == 1
        )
        false_negatives = sum(
            1 for truth, prediction in zip(y_true, predictions) if truth == 1 and prediction == 0
        )
        rows.append(
            {
                "threshold": threshold,
                "precision": precision_score(y_true, predictions, zero_division=0),
                "recall": recall_score(y_true, predictions, zero_division=0),
                "estimated_cost": (
                    false_positives * false_positive_cost
                    + false_negatives * false_negative_cost
                ),
            }
        )
    return rows


truth = [0, 0, 1, 1, 1, 0, 1, 0]
probabilities = [0.10, 0.35, 0.42, 0.80, 0.66, 0.55, 0.30, 0.20]
print(threshold_report(truth, probabilities, [0.30, 0.50, 0.70], 1, 4))
```

This example estimates cost with simple integers so the tradeoff is visible. In real work, cost values should come from product, operations, compliance, or domain experts.

## ⚠️ Common Mistakes

- Treating `0.50` as automatically correct.
- Lowering the threshold until a demo looks impressive.
- Ignoring how many false alarms human reviewers can handle.
- Choosing a threshold on final-test data.
- Presenting probabilities as if they are guaranteed real-world frequencies.

## 💡 Reminder

A threshold belongs in the report because it changes the product behavior.

## 🧼 Clean-Code Lens

- Keep threshold logic in a small function.
- Store threshold candidates and cost assumptions together.
- Use named costs instead of magic numbers.
- Test edge cases such as probability exactly equal to the threshold.
- Keep private record details out of threshold-selection notes.

## 🧪 Practice Tasks

1. Write a threshold policy for an urgent-ticket classifier.
2. Change the false-negative cost and explain how the best threshold might move.
3. Add a test case for a probability exactly equal to the threshold.
4. Write a limitation note explaining that cost assumptions need stakeholder review.

## ✅ Knowledge Check

1. What does lowering a threshold usually do to recall?
2. Why is threshold choice a policy decision?
3. Why should threshold tuning avoid final-test data?
4. What operational problem can too many false positives create?
5. Why are probability scores not the same thing as guaranteed outcomes?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: positive class, candidate thresholds, false-negative cost
END

TASK 2
BEGIN
  CONSIDER: missed-positive penalty, lower threshold, tradeoff
END

TASK 3
BEGIN
  CONSIDER: >= behavior, boundary case, expected prediction
END

TASK 4
BEGIN
  CONSIDER: assumptions, stakeholder review, monitoring
END
```

## 🔗 Resources

- [Python 3.14 documentation: Built-in Functions](https://docs.python.org/3.14/library/functions.html)
- [scikit-learn user guide: Tuning the decision threshold](https://scikit-learn.org/stable/modules/classification_threshold.html)
- [scikit-learn API: precision_recall_curve](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_curve.html)
- [scikit-learn user guide: Probability calibration](https://scikit-learn.org/stable/modules/calibration.html)

## 🧭 Takeaways

- Thresholds turn scores into decisions.
- Precision and recall usually move against each other.
- Costs and human workflow should shape threshold policy.
- Final reports should document the chosen threshold and why it was chosen.

