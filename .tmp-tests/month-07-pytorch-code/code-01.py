import torch


def predict_escalation_score(features: torch.Tensor) -> torch.Tensor:
    weights = torch.tensor([0.015, -0.002, 0.35], dtype=torch.float32)
    bias = torch.tensor(-0.40, dtype=torch.float32)
    raw_score = (features * weights).sum() + bias
    return torch.sigmoid(raw_score)


ticket_features = torch.tensor(
    [120.0, 30.0, 4.0],
    dtype=torch.float32,
)
score = predict_escalation_score(ticket_features)
print(f"Escalation probability estimate: {score.item():.3f}")
