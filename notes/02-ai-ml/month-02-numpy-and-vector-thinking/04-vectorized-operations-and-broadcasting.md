# Vectorized Operations And Broadcasting

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain vectorized operations in everyday language.
- Apply arithmetic to full arrays without manual row loops.
- Explain broadcasting with scalar and column examples.
- Recognize when broadcasting improves clarity and when it hides a mistake.
- Build small derived features from existing numeric columns.

## 🧠 Layman Explanation

Vectorized code is like giving one instruction to a whole classroom instead of walking to each desk and repeating it. NumPy can apply the same arithmetic to many numbers at once because the array layout is regular.

> Key mental model: vectorization means "describe the whole operation," while broadcasting explains how smaller values line up with larger arrays.

Broadcasting is NumPy's rule for making shapes work together. A single number can be added to every value. A row of column weights can be multiplied across every row if the shapes are compatible.

## 🌍 Why This Matters

Feature engineering often creates new numeric signals before model training. For example, a team may convert minutes to hours, combine counts into a risk score, or apply weights from a policy review. Vectorized operations make these transformations shorter, faster, and easier to test when used carefully.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Vectorized operation | One operation applied to many values | Convert all delays from minutes to hours |
| Scalar broadcasting | One value used across an array | Divide all minutes by `60` |
| Row broadcasting | One row of values applied to each row | Multiply each feature by a weight |
| Compatible shapes | Shapes can line up by NumPy rules | `(4, 3)` and `(3,)` work together |
| Incompatible shapes | Shapes cannot line up safely | `(4, 3)` and `(4,)` for row features |

## 💻 Code Example

```python
import numpy as np


FEATURE_NAMES = ("message_words", "account_age_days", "previous_tickets")

features = np.array(
    [
        [120, 45, 2],
        [35, 400, 0],
        [280, 12, 5],
        [90, 80, 1],
    ],
    dtype=np.float64,
)

weights = np.array([0.02, -0.001, 0.8], dtype=np.float64)
weighted_scores = (features * weights).sum(axis=1)

message_kilowords = features[:, 0] / 1_000
account_age_weeks = features[:, 1] / 7

print("Weighted scores:", weighted_scores)
print("Message length in thousands of words:", message_kilowords)
print("Account age in weeks:", account_age_weeks)
```

The `weights` array has shape `(3,)`, so NumPy lines it up with the three columns of `features`. Each row receives the same three weights.

## 🧪 Broadcasting Sanity Checks

| Check | Why It Helps |
|---|---|
| Print `features.shape` and `weights.shape` | Confirms the intended alignment |
| Keep feature names near weights | Prevents accidental weight-column mismatch |
| Use tests with tiny arrays | Makes expected math easy to verify |
| Avoid clever reshaping early | Keeps beginner code reviewable |

## ⚠️ Common Mistakes

- Assuming broadcasting means any two arrays can be combined.
- Applying weights without documenting which feature each weight belongs to.
- Letting a shape error be fixed by random reshaping instead of understanding the contract.
- Creating a score that looks scientific but has no reviewed meaning.
- Using vectorization to hide transformations that should be named and tested.

## 💡 Reminder

Vectorized code should be easier to explain, not harder. If a teammate cannot describe the alignment, slow down.

## 🧼 Clean-Code Lens

- Name derived features clearly.
- Store weights with their feature meaning, not as magic numbers.
- Check shapes before multiplying arrays.
- Keep scoring logic separate from file loading.
- Treat scores as decision-support signals, not final truth.

## 🧪 Practice Tasks

1. Add a derived feature for `previous_tickets_per_account_week`.
2. Print `features.shape` and `weights.shape` before computing the score.
3. Change the weights to emphasize delay risk if a delay column exists.
4. Write one test case using a single row where you can calculate the score by hand.
5. Explain why a weighted score should be reviewed before being used in a customer workflow.

## ✅ Knowledge Check

1. What does vectorization mean in this lesson?
2. Why does a `(3,)` weights array line up with a `(4, 3)` feature table?
3. What could go wrong if feature order changes but weights do not?
4. Why should derived features be named?
5. When can broadcasting become dangerous instead of helpful?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: previous_tickets column, account_age_days / 7, divide safely
END

TASK 2
BEGIN
  CONSIDER: print shapes, expected column count, review before multiplication
END

TASK 3
BEGIN
  CONSIDER: delay column, feature order, reviewed weight meaning
END

TASK 4
BEGIN
  CONSIDER: tiny array, hand math, expected score
END

TASK 5
BEGIN
  CONSIDER: bias, false urgency, business rules, human review
END
```

## 🔗 Resources

- [Python 3.14 `sum` built-in documentation](https://docs.python.org/3.14/library/functions.html#sum)
- [NumPy broadcasting guide](https://numpy.org/doc/stable/user/basics.broadcasting.html)
- [NumPy mathematical functions](https://numpy.org/doc/stable/reference/routines.math.html)

## 🧭 Takeaways

- Vectorized operations describe whole-array math directly.
- Broadcasting lets smaller arrays line up with larger arrays under strict rules.
- Feature weights need documentation and review.
- Fast numeric code still needs clear meaning and tests.
