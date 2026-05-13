# Training Loops, Gradients, And Optimizers

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the purpose of a training loop.
- Use gradients to update model parameters.
- Train a small PyTorch model with an optimizer.
- Avoid validation leakage during training.
- Record loss history for review.

## 🧠 Layman Explanation

Training is practice with feedback. The model guesses, the loss function measures the mistake, and the optimizer adjusts the model's weights. Repeating that cycle gives the model many chances to reduce its mistakes.

Gradients are directions for adjustment. They tell PyTorch which way to move each parameter to reduce the loss.

> Key mental model: a training loop is guess, measure, adjust, repeat.

## 🌍 Why This Matters

In scikit-learn, `.fit()` hides most training details. PyTorch gives you more control, which is useful for custom models but easier to misuse. A professional training loop must make every step visible: zero old gradients, calculate predictions, calculate loss, backpropagate, update parameters, and record evidence.

This is also where performance habits begin. Start with small CPU examples, measure behavior, and only add accelerators, batching, or parallelism when there is a real need.

## 📚 Concept Walkthrough

| Step | Code Pattern | Why It Exists |
|---|---|---|
| Set seed | `torch.manual_seed(7)` | Makes the learning run easier to reproduce |
| Forward pass | `logits = model(x_train)` | Produces predictions |
| Loss | `loss_function(logits, y_train)` | Measures the mistake |
| Clear gradients | `optimizer.zero_grad()` | Prevents old gradients from accumulating |
| Backward pass | `loss.backward()` | Calculates gradients |
| Optimizer step | `optimizer.step()` | Updates parameters |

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
```

The feature scaling in this example is manual and fixed for the tiny teaching dataset. In a real project, scaling rules must be fit only on training data and saved as part of the preprocessing contract.

## ⚠️ Common Mistakes

- Forgetting `optimizer.zero_grad()` and accumulating gradients accidentally.
- Evaluating on training data and calling it validation performance.
- Changing validation data during training.
- Using a high learning rate without checking whether loss becomes unstable.
- Training on unscaled features where one large column dominates updates.

## 💡 Reminder

Training evidence is not just the final score. Keep enough history to know whether the loop behaved sensibly.

## 🧼 Clean-Code Lens

- Keep data construction separate from training.
- Return loss history instead of only printing it.
- Use clear names for training tensors and validation tensors.
- Make epoch count and learning rate visible settings.
- Keep validation out of the optimizer step.

## 🧪 Practice Tasks

1. Change the learning rate and compare first and last loss.
2. Add a check that raises an error if loss becomes `nan`.
3. Split the data into training and validation tensors before training.
4. Record loss every 10 epochs instead of every epoch.
5. Explain why validation data should not be used in `loss.backward()`.

## ✅ Knowledge Check

1. What does a gradient tell the optimizer?
2. Why must old gradients be cleared?
3. What does the optimizer step change?
4. Why is training loss not the same as validation evidence?
5. Why can feature scale affect neural-network training?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: lr values, loss trend, instability
END

TASK 2
BEGIN
  CONSIDER: torch.isnan(loss), ValueError, stop training
END

TASK 3
BEGIN
  CONSIDER: fixed split, x_train, x_valid, no optimizer on validation
END

TASK 4
BEGIN
  CONSIDER: epoch modulo, compact history, review evidence
END

TASK 5
BEGIN
  CONSIDER: leakage, honest evaluation, held-out data
END
```

## 🔗 Resources

- [Python 3.14 documentation: for statements](https://docs.python.org/3.14/tutorial/controlflow.html#for-statements)
- [Python 3.14 documentation: Floating point arithmetic](https://docs.python.org/3.14/tutorial/floatingpoint.html)
- [PyTorch tutorial: Automatic Differentiation with torch.autograd](https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html)
- [PyTorch documentation: torch.optim.SGD](https://docs.pytorch.org/docs/2.11/generated/torch.optim.SGD.html)

## 🧭 Takeaways

- PyTorch training loops make model updates explicit.
- Gradients must be cleared before each update.
- Validation data stays outside the training update.
- Loss history helps reviewers understand whether training behaved reasonably.

