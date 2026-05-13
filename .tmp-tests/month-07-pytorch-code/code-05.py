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
