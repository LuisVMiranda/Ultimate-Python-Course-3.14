# Month 07: Intro To Neural Networks And PyTorch Concepts

## 🎯 Month Goal

By the end of this month, you will be able to explain what a neural network is, represent small datasets as tensors, build a simple PyTorch model, train it with a controlled loop, evaluate it honestly, and package a small neural model experiment as portfolio evidence without overstating what it proves.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Neural-network mental models and tensors | Explain layers, weights, outputs, and tensor shapes |
| 2 | PyTorch modules, losses, and optimization | Build a small `nn.Module` and connect it to a loss function |
| 3 | Training loops and evaluation habits | Train, validate, and record reproducible evidence |
| 4 | Testing, privacy, and capstone reporting | Produce a small neural experiment with quality notes |

## Lessons

1. `01-neural-networks-as-layered-functions.md`
2. `02-tensors-shapes-and-learning-data.md`
3. `03-modules-forward-passes-and-loss-functions.md`
4. `04-training-loops-gradients-and-optimizers.md`
5. `05-evaluation-reproducibility-and-safety-checks.md`
6. `06-small-neural-model-experiment-capstone.md`

## Capstone

Build a small PyTorch neural model experiment that predicts whether a support ticket needs escalation from numeric, privacy-safe features. The capstone must validate tensor shapes, split training and validation data, train a tiny model on CPU, report metrics and loss history, and explain why the result is a learning artifact rather than production evidence.

## Quality Gates

- Learner can explain a neural network as a layered function with learned weights.
- Learner can inspect tensor shape, dtype, and target shape before training.
- Learner can build a small `nn.Module` with a readable `forward()` method.
- Learner can run a simple training loop without leaking validation data into training.
- Learner can write a report that includes metrics, limitations, privacy boundaries, and reproducibility settings.

