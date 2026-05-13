# Modules, Forward Passes, And Loss Functions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small PyTorch model with `nn.Module`.
- Explain what the `forward()` method does.
- Choose a loss function for binary classification.
- Check that model outputs and labels have compatible shapes.
- Separate model definition from training code.

## 🧠 Layman Explanation

A PyTorch module is a reusable machine part. You define the parts once, then call the model with data whenever you need a prediction. The `forward()` method explains how data moves through the part.

A loss function is the model's scorecard. It measures how wrong the model is so training can adjust the weights.

> Key mental model: the model makes a guess, the loss measures the mistake, and training uses that mistake to improve the model.

## 🌍 Why This Matters

Professional neural-network code needs clear boundaries. The model should define the calculation. The training loop should decide how to update it. The evaluation code should measure it. When these responsibilities are mixed together, notebooks become hard to test and easy to misread.

For binary classification, PyTorch commonly pairs a model that returns raw logits with `BCEWithLogitsLoss`. A logit is a raw score before sigmoid conversion. This pairing is numerically stable and avoids applying sigmoid twice.

## 📚 Concept Walkthrough

| Piece | Role | Beginner Check |
|---|---|---|
| `nn.Module` | Base class for models | Does the model keep layers as attributes? |
| `forward()` | Data path through the model | Does input shape match layer expectations? |
| Logit | Raw output score | Do not treat it as a probability yet |
| Loss | Mistake measurement | Does output shape match label shape? |
| `torch.sigmoid` | Probability-style conversion | Use for reporting, not before `BCEWithLogitsLoss` |

## 💻 Code Example

```python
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
```

The model returns logits, not final yes/no decisions. Decisions require a threshold, and threshold choice belongs in evaluation, not inside the model class.

## ⚠️ Common Mistakes

- Applying `sigmoid` inside the model and then using `BCEWithLogitsLoss`.
- Returning shape `(batch,)` while labels use shape `(batch, 1)`.
- Creating layers inside `forward()` instead of in `__init__()`.
- Letting the model read files or mutate global state.
- Treating a low loss on one tiny batch as evidence that the model is useful.

## 💡 Reminder

Keep the model as a calculation object. Data loading, validation, training, and reporting should live outside it.

## 🧼 Clean-Code Lens

- Name the model after the task it supports.
- Keep `forward()` short and predictable.
- Use `nn.Sequential` when the data path is simple.
- Keep thresholds and reporting outside the model class.
- Make feature count explicit instead of hardcoding magic numbers.

## 🧪 Practice Tasks

1. Change the hidden layer from 4 units to 6 units.
2. Add a shape check before calculating loss.
3. Print probabilities without changing the model's returned logits.
4. Explain why `BCEWithLogitsLoss` expects raw logits.
5. Write a small function named `predict_probabilities(model, features)`.

## ✅ Knowledge Check

1. What is the purpose of `nn.Module`?
2. What does the `forward()` method describe?
3. What is a logit?
4. Why should sigmoid not be applied before `BCEWithLogitsLoss`?
5. Why should file loading stay outside the model class?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: first Linear output, second Linear input
END

TASK 2
BEGIN
  CONSIDER: logits.shape, labels.shape, ValueError
END

TASK 3
BEGIN
  CONSIDER: torch.sigmoid after model call, reporting only
END

TASK 4
BEGIN
  CONSIDER: raw score, numerical stability, no double sigmoid
END

TASK 5
BEGIN
  CONSIDER: model.eval, no_grad, sigmoid, returned tensor
END
```

## 🔗 Resources

- [Python 3.14 documentation: Classes](https://docs.python.org/3.14/tutorial/classes.html)
- [Python 3.14 documentation: Data model](https://docs.python.org/3.14/reference/datamodel.html)
- [PyTorch documentation: torch.nn](https://docs.pytorch.org/docs/2.11/nn.html)
- [PyTorch documentation: torch.nn.Module](https://docs.pytorch.org/docs/2.11/generated/torch.nn.Module.html)
- [PyTorch documentation: BCEWithLogitsLoss](https://docs.pytorch.org/docs/2.11/generated/torch.nn.BCEWithLogitsLoss.html)

## 🧭 Takeaways

- `nn.Module` is the standard way to define PyTorch models.
- `forward()` describes the model's calculation.
- Binary classification can use logits plus `BCEWithLogitsLoss`.
- Model code is cleaner when data loading and reporting are separate.

