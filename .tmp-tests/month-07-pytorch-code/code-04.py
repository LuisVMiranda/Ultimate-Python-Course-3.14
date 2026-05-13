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


def build_training_data() -> tuple[torch.Tensor, torch.Tensor]:
    features = torch.tensor(
        [
            [80.0, 120.0, 1.0],
            [240.0, 14.0, 6.0],
            [35.0, 460.0, 0.0],
            [120.0, 90.0, 4.0],
            [70.0, 300.0, 1.0],
            [180.0, 20.0, 5.0],
        ],
        dtype=torch.float32,
    )
    scale = torch.tensor([300.0, 800.0, 8.0], dtype=torch.float32)
    labels = torch.tensor([[0.0], [1.0], [0.0], [1.0], [0.0], [1.0]], dtype=torch.float32)
    return features / scale, labels


def train_model(epochs: int = 80) -> tuple[TicketEscalationModel, list[float]]:
    torch.manual_seed(7)
    x_train, y_train = build_training_data()
    model = TicketEscalationModel()
    loss_function = nn.BCEWithLogitsLoss()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.4)
    losses: list[float] = []

    model.train()
    for _epoch in range(epochs):
        logits = model(x_train)
        loss = loss_function(logits, y_train)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        losses.append(round(loss.item(), 4))

    return model, losses


trained_model, loss_history = train_model()
print({"first_loss": loss_history[0], "last_loss": loss_history[-1]})
