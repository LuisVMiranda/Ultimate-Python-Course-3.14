# Evaluation, Reproducibility, And Safety Checks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Evaluate a PyTorch model without updating its weights.
- Convert logits into probability-style scores for reporting.
- Apply a threshold to make binary predictions.
- Record reproducibility settings for a small experiment.
- Add simple safety checks around private data and model claims.

## 🧠 Layman Explanation

Evaluation is the exam after practice. During training, the model is allowed to learn from the answers. During evaluation, the model must answer examples that were held back. That is how you learn whether the model might generalize beyond memorizing practice data.

Reproducibility means another person can rerun your experiment and understand the settings that shaped the result.

> Key mental model: evaluation is a locked-room check where the model can look at the questions but not study the answers.

## 🌍 Why This Matters

Neural networks can look impressive while being brittle. A small teaching model can memorize tiny data, perform differently under a new random seed, or produce a misleading percentage. Professional reporting must include split policy, seed, metric definition, threshold, limitations, and privacy boundaries.

Safety also matters because ML examples often start from real user data. Public course projects should use synthetic or anonymized records and aggregate reports.

## 📚 Concept Walkthrough

| Check | Purpose | Professional Habit |
|---|---|---|
| `model.eval()` | Turns off training-specific behavior | Use before validation and prediction |
| `torch.no_grad()` | Avoids tracking gradients | Saves memory and prevents accidental updates |
| Threshold | Converts probability to decision | Document why the cutoff was chosen |
| Seed | Controls repeatable randomness | Record it in the report |
| Limitation note | Prevents overclaiming | Say what the model does not prove |

## 💻 Code Example

```python
import torch
from torch import nn


class TicketEscalationModel(nn.Module):
    def __init__(self) -> None:
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(3, 4),
            nn.ReLU(),
            nn.Linear(4, 1),
        )

    def forward(self, features: torch.Tensor) -> torch.Tensor:
        return self.network(features)


def accuracy_from_logits(logits: torch.Tensor, labels: torch.Tensor, threshold: float = 0.5) -> float:
    probabilities = torch.sigmoid(logits)
    predictions = (probabilities >= threshold).to(dtype=torch.float32)
    correct = (predictions == labels).to(dtype=torch.float32).mean()
    return correct.item()


def evaluate_untrained_smoke_test() -> dict[str, object]:
    torch.manual_seed(7)
    model = TicketEscalationModel()
    x_valid = torch.tensor(
        [
            [0.30, 0.10, 0.50],
            [0.12, 0.80, 0.00],
        ],
        dtype=torch.float32,
    )
    y_valid = torch.tensor([[1.0], [0.0]], dtype=torch.float32)

    model.eval()
    with torch.no_grad():
        logits = model(x_valid)
        accuracy = accuracy_from_logits(logits, y_valid)

    return {
        "validation_rows": x_valid.shape[0],
        "threshold": 0.5,
        "accuracy": round(accuracy, 3),
        "privacy_note": "uses numeric synthetic features only",
        "claim_limit": "smoke test only, not trained model evidence",
    }


print(evaluate_untrained_smoke_test())
```

This example evaluates an untrained model only to demonstrate evaluation mechanics. A real report must make that limitation obvious instead of hiding it behind a metric.

## ⚠️ Common Mistakes

- Forgetting `model.eval()` before validation.
- Calculating validation loss while gradients are still being tracked.
- Reporting accuracy without threshold, data size, or split policy.
- Reusing validation data repeatedly until it effectively becomes training guidance.
- Publishing row-level examples that can identify users or internal cases.

## 💡 Reminder

A metric without context is easy to misuse. Always attach the data size, split policy, threshold, and limitations.

## 🧼 Clean-Code Lens

- Put metric calculations in named functions.
- Use `with torch.no_grad()` for validation and inference examples.
- Return dictionaries that can become JSON reports.
- Keep private fields out of report samples.
- Write limitation notes in the same artifact as the metric.

## 🧪 Practice Tasks

1. Add precision and recall for the validation predictions.
2. Change the threshold to `0.7` and explain the tradeoff.
3. Add `seed`, `model_version`, and `feature_names` to the report.
4. Add a check that validation rows must be at least 2 for this toy example.
5. Write a limitation note for a model trained on fewer than 100 rows.

## ✅ Knowledge Check

1. Why does evaluation use `model.eval()`?
2. What does `torch.no_grad()` prevent?
3. Why does a threshold need to be documented?
4. Why is a metric on two rows weak evidence?
5. What should public reports exclude for privacy?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: predictions, labels, true positives, false positives, false negatives
END

TASK 2
BEGIN
  CONSIDER: fewer positives, precision recall tradeoff, documented threshold
END

TASK 3
BEGIN
  CONSIDER: report dictionary, reproducibility, feature contract
END

TASK 4
BEGIN
  CONSIDER: row count, ValueError, weak evidence warning
END

TASK 5
BEGIN
  CONSIDER: small sample, high variance, no production claim
END
```

## 🔗 Resources

- [Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [PyTorch documentation: Reproducibility](https://docs.pytorch.org/docs/2.11/notes/randomness.html)
- [PyTorch documentation: torch.no_grad](https://docs.pytorch.org/docs/2.11/generated/torch.no_grad.html)

## 🧭 Takeaways

- Evaluation should not update model weights.
- Thresholds turn probabilities into decisions and must be documented.
- Reproducibility settings belong in the report.
- Public ML artifacts should use aggregate evidence and privacy-safe examples.

