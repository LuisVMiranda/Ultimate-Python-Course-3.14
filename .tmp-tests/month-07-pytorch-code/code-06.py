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
