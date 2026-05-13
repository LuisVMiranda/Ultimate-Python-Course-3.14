# Tensors, Shapes, And Learning Data

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Represent a small feature table as a PyTorch tensor.
- Explain tensor shape and dtype in beginner-friendly terms.
- Separate features from labels before training.
- Validate tensor dimensions before passing data into a model.
- Explain why shape checks prevent confusing neural-network bugs.

## 🧠 Layman Explanation

A tensor is a box of numbers with a shape label. A single support ticket might be one row with three numbers. A batch of support tickets is many rows, each with the same three numbers. The shape tells PyTorch how the numbers are organized.

If a recipe expects twelve cupcakes and you hand it twelve ingredients in one pile, the count is not enough. The arrangement matters. Neural networks care about both values and shape.

> Key mental model: tensor shape is the address system that tells the model which numbers belong together.

## 🌍 Why This Matters

Many beginner PyTorch errors are not deep theory problems. They are shape, dtype, or label-format problems. Professional ML engineers inspect data before training because a model can only learn from tensors that match the intended contract.

Shape checks also support privacy. If public examples use numeric aggregate features instead of raw message text, learners can practice safely without copying private data into notebooks.

## 📚 Concept Walkthrough

| Tensor Piece | Example | Meaning |
|---|---|---|
| Feature tensor | Shape `(8, 3)` | 8 examples, 3 features each |
| Label tensor | Shape `(8, 1)` | 8 target values, one per example |
| dtype | `torch.float32` | Numeric precision used by training |
| Batch | Several rows at once | Efficient training unit |
| Device | CPU or accelerator | Where tensor calculations run |

For beginner CPU examples, `torch.float32` is a practical default for features and binary labels. More advanced work may use specialized dtypes or accelerators, but the first job is to make the shape correct.

## 💻 Code Example

```python
import torch


FEATURE_COUNT = 3


def build_learning_tensors() -> tuple[torch.Tensor, torch.Tensor]:
    features = torch.tensor(
        [
            [80.0, 120.0, 1.0],
            [240.0, 14.0, 6.0],
            [35.0, 460.0, 0.0],
            [120.0, 90.0, 4.0],
            [70.0, 300.0, 1.0],
            [180.0, 20.0, 5.0],
            [55.0, 800.0, 0.0],
            [145.0, 45.0, 3.0],
        ],
        dtype=torch.float32,
    )
    labels = torch.tensor(
        [[0.0], [1.0], [0.0], [1.0], [0.0], [1.0], [0.0], [1.0]],
        dtype=torch.float32,
    )
    return features, labels


def validate_tensors(features: torch.Tensor, labels: torch.Tensor) -> None:
    if features.ndim != 2:
        raise ValueError("features must be a 2D tensor shaped as rows and columns")
    if features.shape[1] != FEATURE_COUNT:
        raise ValueError(f"expected {FEATURE_COUNT} features per row")
    if labels.shape != (features.shape[0], 1):
        raise ValueError("labels must have one target value for each feature row")
    if not torch.is_floating_point(features) or not torch.is_floating_point(labels):
        raise TypeError("features and labels must use floating point tensors")


x, y = build_learning_tensors()
validate_tensors(x, y)
print({"features_shape": tuple(x.shape), "labels_shape": tuple(y.shape)})
```

The labels use shape `(rows, 1)` because the model will output one score per row. That small detail prevents a class of confusing loss-function warnings and incorrect broadcasting.

## ⚠️ Common Mistakes

- Passing one example shaped `(3,)` when the model expects rows shaped `(batch, 3)`.
- Keeping labels as strings such as `"yes"` and `"no"` instead of numeric targets.
- Mixing integers, floats, and missing values without a clear conversion rule.
- Training on raw private text before creating a privacy-safe feature contract.
- Ignoring shape warnings because the code still prints a number.

## 💡 Reminder

Before training, inspect `shape`, `dtype`, and label alignment. That habit prevents wasted debugging time.

## 🧼 Clean-Code Lens

- Put tensor construction in a function.
- Put shape validation in a separate function.
- Use constants for expected feature counts.
- Keep feature order documented.
- Avoid hidden conversion rules in the middle of training.

## 🧪 Practice Tasks

1. Add a fourth feature and update `FEATURE_COUNT`.
2. Make labels one-dimensional on purpose, then fix the validation error.
3. Add a `feature_names` list and compare its length to `FEATURE_COUNT`.
4. Add a check that rejects negative `message_words`.
5. Write a short note explaining why raw ticket messages are excluded.

## ✅ Knowledge Check

1. What does shape `(8, 3)` mean in this lesson?
2. Why should labels have one value for each feature row?
3. Why is `torch.float32` a practical beginner default?
4. What is a common source of shape bugs in binary classification?
5. Why does privacy matter before tensors are created?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: feature rows, constant, validation rule
END

TASK 2
BEGIN
  CONSIDER: labels shape, unsqueeze or nested lists, one column
END

TASK 3
BEGIN
  CONSIDER: len(feature_names), FEATURE_COUNT, readable error
END

TASK 4
BEGIN
  CONSIDER: column index, comparison, any negative values
END

TASK 5
BEGIN
  CONSIDER: privacy, identifiers, sensitive free text, public examples
END
```

## 🔗 Resources

- [Python 3.14 documentation: Built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Python 3.14 documentation: Data structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [PyTorch documentation: torch.Tensor](https://docs.pytorch.org/docs/2.11/tensors.html)
- [PyTorch developer note: Broadcasting semantics](https://docs.pytorch.org/docs/2.11/notes/broadcasting.html)

## 🧭 Takeaways

- Tensors are numeric containers with shape, dtype, and device.
- Shape validation belongs before training.
- Labels must align with feature rows.
- Privacy-safe numeric features are better teaching material than raw private text.

