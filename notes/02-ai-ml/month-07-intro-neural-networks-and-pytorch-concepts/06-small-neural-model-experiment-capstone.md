# Small Neural Model Experiment Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small CPU-first PyTorch experiment.
- Validate feature and label tensor shapes.
- Train and evaluate a tiny neural network.
- Export a JSON report with reproducibility and limitation notes.
- Explain why the capstone is portfolio evidence but not production proof.

## 🧠 Layman Explanation

This capstone is a mini lab report. You prepare safe numeric data, train a small model, test it on held-out rows, and write down exactly what happened. The goal is not to create an impressive model. The goal is to prove that you can run a neural experiment responsibly.

> Key mental model: a good neural-network capstone is an experiment with evidence, not a magic prediction demo.

## 🌍 Why This Matters

Employers do not need another notebook that says "trained a neural net" without context. They need evidence that you understand data contracts, model boundaries, training loops, validation, reproducibility, and privacy. This capstone creates a reviewable artifact that connects beginner PyTorch skills to professional habits.

The dataset is intentionally tiny and synthetic. That makes it safe for learning, but it also means the metrics are not business evidence.

## 📚 Concept Walkthrough

| Capstone Piece | Requirement | Review Question |
|---|---|---|
| Data contract | Numeric synthetic features only | Are private text and identifiers excluded? |
| Validation | Shape, dtype, and row alignment checks | Does bad input fail early? |
| Training | CPU-first loop with fixed seed | Can another learner rerun it? |
| Evaluation | Held-out validation rows | Is the model measured outside training? |
| Report | JSON settings, metrics, and limitations | Are claims honest and searchable? |

## 💻 Code Example

```python
import json
from dataclasses import asdict, dataclass
from pathlib import Path

import torch
from torch import nn


FEATURE_NAMES = ["message_words_scaled", "account_age_scaled", "previous_tickets_scaled"]


@dataclass(frozen=True)
class ExperimentSettings:
    project: str
    seed: int
    epochs: int
    learning_rate: float
    threshold: float


class TicketEscalationModel(nn.Module):
    def __init__(self, feature_count: int) -> None:
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(feature_count, 5),
            nn.ReLU(),
            nn.Linear(5, 1),
        )

    def forward(self, features: torch.Tensor) -> torch.Tensor:
        return self.network(features)


def build_dataset() -> tuple[torch.Tensor, torch.Tensor]:
    raw_features = torch.tensor(
        [
            [80.0, 120.0, 1.0],
            [240.0, 14.0, 6.0],
            [35.0, 460.0, 0.0],
            [120.0, 90.0, 4.0],
            [70.0, 300.0, 1.0],
            [180.0, 20.0, 5.0],
            [55.0, 800.0, 0.0],
            [145.0, 45.0, 3.0],
            [90.0, 210.0, 2.0],
            [260.0, 10.0, 7.0],
        ],
        dtype=torch.float32,
    )
    scale = torch.tensor([300.0, 800.0, 8.0], dtype=torch.float32)
    labels = torch.tensor(
        [[0.0], [1.0], [0.0], [1.0], [0.0], [1.0], [0.0], [1.0], [0.0], [1.0]],
        dtype=torch.float32,
    )
    return raw_features / scale, labels


def validate_dataset(features: torch.Tensor, labels: torch.Tensor) -> None:
    if features.ndim != 2:
        raise ValueError("features must be two-dimensional")
    if features.shape[1] != len(FEATURE_NAMES):
        raise ValueError("feature column count does not match FEATURE_NAMES")
    if labels.shape != (features.shape[0], 1):
        raise ValueError("labels must have one row per feature row")
    if not torch.is_floating_point(features) or not torch.is_floating_point(labels):
        raise TypeError("features and labels must be floating point tensors")


def split_dataset(
    features: torch.Tensor,
    labels: torch.Tensor,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
    train_indices = torch.tensor([0, 1, 2, 3, 4, 5, 6, 7])
    valid_indices = torch.tensor([8, 9])
    return features[train_indices], labels[train_indices], features[valid_indices], labels[valid_indices]


def train_model(
    settings: ExperimentSettings,
    x_train: torch.Tensor,
    y_train: torch.Tensor,
) -> tuple[TicketEscalationModel, list[float]]:
    torch.manual_seed(settings.seed)
    model = TicketEscalationModel(feature_count=x_train.shape[1])
    loss_function = nn.BCEWithLogitsLoss()
    optimizer = torch.optim.SGD(model.parameters(), lr=settings.learning_rate)
    loss_history: list[float] = []

    model.train()
    for _epoch in range(settings.epochs):
        logits = model(x_train)
        loss = loss_function(logits, y_train)
        if torch.isnan(loss):
            raise ValueError("training loss became NaN")

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        loss_history.append(round(loss.item(), 4))

    return model, loss_history


def evaluate_model(
    model: TicketEscalationModel,
    x_valid: torch.Tensor,
    y_valid: torch.Tensor,
    threshold: float,
) -> dict[str, float]:
    model.eval()
    with torch.no_grad():
        logits = model(x_valid)
        probabilities = torch.sigmoid(logits)
        predictions = (probabilities >= threshold).to(dtype=torch.float32)
        accuracy = (predictions == y_valid).to(dtype=torch.float32).mean().item()
        validation_loss = nn.BCEWithLogitsLoss()(logits, y_valid).item()

    return {
        "validation_loss": round(validation_loss, 4),
        "accuracy": round(accuracy, 4),
        "average_probability": round(probabilities.mean().item(), 4),
    }


def run_experiment(output_path: Path) -> dict[str, object]:
    settings = ExperimentSettings(
        project="small-neural-ticket-escalation-experiment",
        seed=7,
        epochs=120,
        learning_rate=0.35,
        threshold=0.5,
    )
    features, labels = build_dataset()
    validate_dataset(features, labels)
    x_train, y_train, x_valid, y_valid = split_dataset(features, labels)
    model, loss_history = train_model(settings, x_train, y_train)
    metrics = evaluate_model(model, x_valid, y_valid, settings.threshold)

    report: dict[str, object] = {
        "settings": asdict(settings),
        "feature_names": FEATURE_NAMES,
        "split": {
            "training_rows": x_train.shape[0],
            "validation_rows": x_valid.shape[0],
            "policy": "fixed toy split for teaching only",
        },
        "metrics": metrics,
        "loss": {
            "first": loss_history[0],
            "last": loss_history[-1],
            "checkpoints": loss_history[::30],
        },
        "privacy_policy": "Synthetic numeric features only; no raw messages, names, emails, or ticket IDs.",
        "limitations": [
            "Dataset is too small for production claims.",
            "Validation set has only two rows.",
            "No monitoring, calibration, fairness review, or deployment plan is included.",
        ],
        "recommendation": "portfolio_learning_artifact_not_production_ready",
    }
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


experiment_report = run_experiment(Path("neural-experiment-report.json"))
print(json.dumps(experiment_report, indent=2))
```

The code writes a report instead of saving a model file. Model persistence, loading security, deployment, monitoring, and rollback planning belong in later production-focused lessons.

## 📝 Capstone Report Outline

| Section | What To Include |
|---|---|
| Settings | Project, seed, epochs, learning rate, threshold |
| Features | Feature names and privacy exclusions |
| Split | Training rows, validation rows, split policy |
| Metrics | Validation loss, accuracy, probability summary |
| Loss history | First, last, and checkpoint losses |
| Limitations | Data size, validation weakness, missing production controls |
| Recommendation | Portfolio-ready, revise, collect more data, or stop |

## ⚠️ Common Mistakes

- Saving a model file while ignoring trusted-loading and version risks.
- Reporting validation accuracy without saying the validation set has two rows.
- Hiding the feature contract and making the project impossible to review.
- Letting raw support-ticket messages enter a public portfolio repository.
- Treating a decreasing loss as proof that the model is useful.

## 💡 Reminder

A strong beginner capstone is honest about its limits. The evidence quality matters more than the size of the neural network.

## 🧼 Clean-Code Lens

- Keep settings in a dataclass.
- Keep dataset construction, validation, splitting, training, evaluation, and reporting separate.
- Use stable feature names.
- Export review evidence as JSON.
- Make limitation notes part of the artifact, not an afterthought.

## 🧪 Practice Tasks

1. Add `minimum_validation_rows` to `ExperimentSettings`.
2. Add precision and recall to the evaluation report.
3. Save the final report to a `reports/` folder and create the folder safely.
4. Add a test that verifies `validate_dataset()` rejects one-dimensional features.
5. Write a portfolio README paragraph explaining why this is not production-ready.

## ✅ Knowledge Check

1. What makes this capstone a neural model experiment?
2. Why does the code validate tensor shapes before training?
3. Why is the validation metric weak evidence in this example?
4. Why does the report list privacy policy and limitations?
5. What production concerns are intentionally delayed?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass field, validation row check, report setting
END

TASK 2
BEGIN
  CONSIDER: predictions, labels, true positives, false positives, false negatives
END

TASK 3
BEGIN
  CONSIDER: Path mkdir, parents, exist_ok, output path
END

TASK 4
BEGIN
  CONSIDER: tensor shape, validate_dataset, expected ValueError
END

TASK 5
BEGIN
  CONSIDER: tiny synthetic data, no monitoring, no security review, learning artifact
END
```

## 🔗 Resources

- [Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [PyTorch documentation: torch.nn](https://docs.pytorch.org/docs/2.11/nn.html)
- [PyTorch documentation: Reproducibility](https://docs.pytorch.org/docs/2.11/notes/randomness.html)
- [PyTorch documentation: Serialization semantics](https://docs.pytorch.org/docs/2.11/notes/serialization.html)

## 🧭 Takeaways

- A PyTorch capstone should be a reproducible experiment with visible evidence.
- Tensor validation prevents confusing training bugs.
- Tiny validation metrics must be presented with strong limitations.
- Portfolio artifacts should publish reports and reasoning, not private rows or unsafe model files.

