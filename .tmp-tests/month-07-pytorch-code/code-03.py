import torch
from torch import nn


class TicketEscalationModel(nn.Module):
    def __init__(self, feature_count: int) -> None:
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(feature_count, 4),
            nn.ReLU(),
            nn.Linear(4, 1),
        )

    def forward(self, features: torch.Tensor) -> torch.Tensor:
        return self.network(features)


def build_sample_batch() -> tuple[torch.Tensor, torch.Tensor]:
    features = torch.tensor(
        [
            [80.0, 120.0, 1.0],
            [240.0, 14.0, 6.0],
            [35.0, 460.0, 0.0],
            [120.0, 90.0, 4.0],
        ],
        dtype=torch.float32,
    )
    labels = torch.tensor([[0.0], [1.0], [0.0], [1.0]], dtype=torch.float32)
    return features, labels


torch.manual_seed(7)
x_batch, y_batch = build_sample_batch()
model = TicketEscalationModel(feature_count=x_batch.shape[1])
loss_function = nn.BCEWithLogitsLoss()

logits = model(x_batch)
loss = loss_function(logits, y_batch)
probabilities = torch.sigmoid(logits)

print({"logits_shape": tuple(logits.shape), "loss": round(loss.item(), 4)})
print([round(value, 3) for value in probabilities.flatten().tolist()])
