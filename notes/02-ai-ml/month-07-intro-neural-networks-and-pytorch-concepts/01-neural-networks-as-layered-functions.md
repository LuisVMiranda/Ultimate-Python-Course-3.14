# Neural Networks As Layered Functions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a neural network in plain language.
- Describe weights, bias, layers, activations, and outputs.
- Compare neural networks with the scikit-learn models used earlier.
- Use a tiny PyTorch example to make a prediction.
- Explain why small neural examples are learning tools, not proof of business value.

## 🧠 Layman Explanation

A neural network is a stack of adjustable decision steps. Imagine a support desk lead who looks at a ticket and asks several small questions: Is the message long? Is the account new? Has this customer opened many tickets before? A neural network learns how strongly each signal should matter.

The network does not understand the ticket like a person. It turns numbers into other numbers until the final number can be interpreted as a prediction.

> Key mental model: a neural network is a layered function whose knobs are adjusted by examples.

## 🌍 Why This Matters

PyTorch is widely used for modern deep learning work: image models, text models, ranking systems, speech systems, and research prototypes. Even when you later use higher-level libraries or hosted AI APIs, understanding the basic neural-network loop helps you review claims, debug shape errors, and avoid treating model output as magic.

For this course, neural networks come after datasets, NumPy, pandas, scikit-learn, metrics, and pipelines because professional ML still starts with data quality and honest evaluation.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Input features | Numbers describing one example | Ticket length, account age, previous tickets |
| Weight | How much a signal matters | Long messages may increase escalation risk |
| Bias | A starting adjustment | The model can shift predictions up or down |
| Layer | A group of calculations | Transform raw features into learned signals |
| Activation | A non-linear bend | Lets the model learn patterns beyond straight lines |
| Output | Final score or prediction | Escalate or do not escalate |

PyTorch uses tensors as its main data structure. A tensor is like a NumPy array that can also participate in automatic differentiation, which is how PyTorch calculates how model parameters should change during training.

## 💻 Code Example

```python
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
```

This example is not training yet. It shows the shape of a neural calculation: inputs, weights, bias, a raw score, and an activation. In later lessons, PyTorch will learn the weights instead of us writing them by hand.

## ⚠️ Common Mistakes

- Treating a neural network as a thinking system instead of a numeric function.
- Starting with a large architecture before checking the dataset and labels.
- Forgetting that outputs are estimates, not facts.
- Comparing models without the same validation split.
- Publishing examples that include private text, identifiers, or customer details.

## 💡 Reminder

Neural networks are powerful, but they do not remove the need for data review, baseline comparison, and honest limitations.

## 🧼 Clean-Code Lens

- Keep feature preparation outside the model.
- Name model inputs by their meaning before converting them to tensors.
- Use small functions for scoring, training, and reporting.
- Keep raw private data out of public examples.
- Record assumptions before claiming a model is useful.

## 🧪 Practice Tasks

1. Add a fourth feature called `hours_since_last_reply` and update the manual weights.
2. Change one feature at a time and observe how the score changes.
3. Write a short paragraph explaining why this hand-written example is not a trained model.
4. Add a validation check that rejects tensors with the wrong number of features.
5. Write a baseline rule that escalates when `previous_tickets >= 4`.

## ✅ Knowledge Check

1. What does it mean to call a neural network a layered function?
2. What are weights and bias used for?
3. Why is a sigmoid useful for a binary probability-style output?
4. Why should a neural model be compared against a simple baseline?
5. What privacy risk appears in support-ticket ML examples?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: tensor length, weight length, feature meaning
END

TASK 2
BEGIN
  CONSIDER: one variable changed, printed score, interpretation
END

TASK 3
BEGIN
  CONSIDER: no labels, no optimizer, fixed weights, no validation
END

TASK 4
BEGIN
  CONSIDER: shape check, ValueError, expected feature count
END

TASK 5
BEGIN
  CONSIDER: if previous_tickets threshold, baseline comparison
END
```

## 🔗 Resources

- [Python 3.14 documentation: Floating point arithmetic](https://docs.python.org/3.14/tutorial/floatingpoint.html)
- [Python 3.14 documentation: Data structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [PyTorch documentation: torch.Tensor](https://docs.pytorch.org/docs/2.11/tensors.html)
- [PyTorch tutorials: Build the Neural Network](https://docs.pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html)

## 🧭 Takeaways

- A neural network is a numeric function with adjustable parameters.
- PyTorch tensors carry the numbers used by the model.
- Good ML still depends on clean data, clear baselines, and honest evaluation.
- Support-ticket examples must avoid exposing private text or identifiers.

