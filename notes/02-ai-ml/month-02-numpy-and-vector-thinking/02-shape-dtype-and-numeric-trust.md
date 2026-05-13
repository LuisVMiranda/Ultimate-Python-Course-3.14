# Shape, Dtype, And Numeric Trust

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain shape, dimension, and dtype in plain language.
- Validate that an array has the expected number of columns.
- Detect non-finite values such as `nan` and infinity.
- Choose numeric dtypes with simple professional judgment.
- Write defensive checks before feature transformations.

## 🧠 Layman Explanation

Shape tells you the size of the container. Dtype tells you what kind of material is inside the container. If shape is wrong, the program may read the wrong column. If dtype is wrong, the math may behave differently than expected.

> Key mental model: shape is the map, dtype is the material, and validation is the inspection before you build on top of them.

For ML learners, this matters because bad arrays can still run. A model may accept wrong columns, missing values, or misleading numeric types and produce confident nonsense.

## 🌍 Why This Matters

Data teams often receive files from exports, dashboards, vendors, or earlier scripts. Column order changes. Empty cells appear. A value like `"unknown"` sneaks into a numeric column. A division creates `nan`. Professionals catch these issues before training because model evaluation cannot repair a broken feature contract after the fact.

## 📚 Concept Walkthrough

| Concept | Plain Meaning | Professional Check |
|---|---|---|
| `ndim` | Number of directions in the array | Is this a table or a single row? |
| `shape` | Size along each direction | Are rows and columns expected? |
| `dtype` | How values are stored | Are values numeric and precise enough? |
| `nan` | Missing or invalid numeric result | Should this row be fixed or rejected? |
| Infinity | Value beyond normal numeric range | Did division or scaling fail? |

## 💻 Code Example

```python
import numpy as np


EXPECTED_COLUMNS = 3


def validate_feature_array(features: np.ndarray) -> None:
    if features.ndim != 2:
        raise ValueError("features must be a two-dimensional table")
    if features.shape[1] != EXPECTED_COLUMNS:
        raise ValueError(f"expected {EXPECTED_COLUMNS} columns, got {features.shape[1]}")
    if not np.issubdtype(features.dtype, np.number):
        raise TypeError("features must contain numeric values")
    if not np.isfinite(features).all():
        raise ValueError("features contain nan or infinity")


features = np.array(
    [
        [120, 45, 2],
        [35, 400, 0],
        [280, 12, 5],
    ],
    dtype=np.float64,
)

validate_feature_array(features)
print("Feature table passed validation.")
```

This function does not train a model. It protects the input contract so later model work starts from a trustworthy table.

## 🧮 Choosing Dtypes Carefully

| Situation | Useful dtype | Reason |
|---|---|---|
| Counts and flags | Integer or boolean | Exact whole-number meaning |
| Model features and ratios | `float64` | Common, flexible numeric default |
| Huge image tensors later | Smaller floats may matter | Memory and speed tradeoff |
| Money-like values | Avoid float for source-of-truth money | Use `Decimal` before ML summaries |

## ⚠️ Common Mistakes

- Checking only row count and ignoring column count.
- Accepting one-dimensional arrays when the code expects a table.
- Letting `nan` values travel into model training unnoticed.
- Choosing a tiny dtype to save memory before measuring the real problem.
- Treating dtype choice as a performance trick instead of a correctness decision.

## 💡 Reminder

Validate the array contract before transforming it. Later code should not guess what the input means.

## 🧼 Clean-Code Lens

- Put validation in a named function.
- Raise clear errors that explain the broken contract.
- Keep expected column count near the feature-name contract.
- Use `np.isfinite` for numeric safety checks.
- Document any dtype that is chosen for memory or performance reasons.

## 🧪 Practice Tasks

1. Change the example to reject arrays with zero rows.
2. Create a small array containing `np.nan` and predict what validation should do.
3. Add `FEATURE_NAMES` and check that its length matches `EXPECTED_COLUMNS`.
4. Explain why `float64` is usually fine for feature values but not for exact ledger balances.
5. Write one error message that would help a teammate fix a bad export.

## ✅ Knowledge Check

1. What is the difference between `shape` and `dtype`?
2. Why is `features.ndim != 2` a useful validation check?
3. What does `np.isfinite(features).all()` protect against?
4. Why can a wrong column count be more dangerous than a crash?
5. When should a dtype choice be documented?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: features.shape[0], ValueError, empty export
END

TASK 2
BEGIN
  CONSIDER: np.nan, np.isfinite, rejected input
END

TASK 3
BEGIN
  CONSIDER: len(FEATURE_NAMES), EXPECTED_COLUMNS, single contract
END

TASK 4
BEGIN
  CONSIDER: measured features, binary floating point, Decimal for money records
END

TASK 5
BEGIN
  CONSIDER: expected columns, actual columns, source file, next action
END
```

## 🔗 Resources

- [Python 3.14 floating-point tutorial](https://docs.python.org/3.14/tutorial/floatingpoint.html)
- [NumPy data types reference](https://numpy.org/doc/stable/reference/arrays.dtypes.html)
- [NumPy `isfinite` reference](https://numpy.org/doc/stable/reference/generated/numpy.isfinite.html)

## 🧭 Takeaways

- Shape tells you whether the array layout matches the feature contract.
- Dtype tells you how values are represented.
- `nan` and infinity should be treated as data-quality issues, not ignored.
- Defensive validation makes later ML experiments easier to trust.
