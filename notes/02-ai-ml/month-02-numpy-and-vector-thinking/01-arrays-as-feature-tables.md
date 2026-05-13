# Arrays As Feature Tables

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why ML projects use arrays instead of only Python lists.
- Convert numeric feature rows into a NumPy array.
- Inspect rows, columns, shape, and dtype before doing math.
- Keep feature names outside the numeric array in a clear contract.
- Avoid mixing private identifiers with model-ready numeric features.

## 🧠 Layman Explanation

A NumPy array is like a spreadsheet section where every cell is meant to be the same kind of value. Python lists are flexible lunch boxes: they can hold numbers, text, dates, and nested objects all together. NumPy arrays are more like measured trays in a factory: they are strict, compact, and fast when you need the same operation applied many times.

> Key mental model: a feature array is not "the dataset"; it is the numeric part of the dataset after you decide what each column means.

In AI and ML work, arrays usually hold features: numbers that describe examples. A row might describe one support ticket, and each column might represent text length, account age, number of previous tickets, or response delay.

## 🌍 Why This Matters

Most ML libraries expect numeric arrays. If a learner cannot inspect shape and columns carefully, they can train on the wrong values, leak private data, or create results that cannot be reproduced. Professional teams treat arrays as contracts: column 0 means one thing, column 1 means another thing, and the code documents that mapping.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Array | A compact grid of same-kind values | Store model-ready numeric features |
| Row | One example | One support ticket |
| Column | One measured feature | Message length or account age |
| Shape | Row and column count | Confirm data layout before training |
| dtype | Stored value type | Detect strings or objects that should not be there |
| Feature names | Human labels for columns | Keep code and reports understandable |

## 💻 Code Example

```python
import numpy as np


FEATURE_NAMES = ("message_words", "account_age_days", "previous_tickets")


def build_feature_array(rows: list[dict[str, int]]) -> np.ndarray:
    values = [
        [row["message_words"], row["account_age_days"], row["previous_tickets"]]
        for row in rows
    ]
    return np.array(values, dtype=np.float64)


ticket_rows = [
    {"message_words": 120, "account_age_days": 45, "previous_tickets": 2},
    {"message_words": 35, "account_age_days": 400, "previous_tickets": 0},
    {"message_words": 280, "account_age_days": 12, "previous_tickets": 5},
]

features = build_feature_array(ticket_rows)

print(FEATURE_NAMES)
print(features.shape)
print(features.dtype)
print(features)
```

The feature names stay as a separate tuple because NumPy arrays do not carry beginner-friendly column labels by default. That separation is normal: the array is for numeric work, and the names are for humans and documentation.

## 🧭 Reading The Output

| Output | Meaning | Review Question |
|---|---|---|
| `(3, 3)` | Three examples and three features | Did we expect exactly three columns? |
| `float64` | Values are stored as floating-point numbers | Is floating-point safe for these features? |
| Feature tuple | Column order contract | Does every transformation preserve the order? |

## ⚠️ Common Mistakes

- Treating a NumPy array as if it remembers column names.
- Letting IDs, emails, names, or free text slip into numeric model features.
- Building arrays from dictionaries without a fixed feature order.
- Ignoring dtype and accidentally creating an `object` array.
- Assuming "fast" means "safe" or "correct."

## 💡 Reminder

Before model training, say out loud what each row and each column means.

## 🧼 Clean-Code Lens

- Store feature names in one clear tuple or list.
- Convert to a numeric dtype intentionally.
- Validate that every row has the required keys.
- Keep private identifiers outside the feature matrix.
- Use small builder functions so feature creation can be tested.

## 🧪 Practice Tasks

1. Add a fourth feature named `days_since_last_reply`.
2. Write a short comment explaining why customer email should not be included in the numeric array.
3. Add a check that rejects rows missing one required feature.
4. Print the first row and explain each value using `FEATURE_NAMES`.
5. Describe one reason `float64` is acceptable here and one case where it would not be enough.

## ✅ Knowledge Check

1. Why do ML tools often prefer numeric arrays over mixed Python lists?
2. What does `features.shape` tell you in the example?
3. Why should feature names be stored separately and clearly?
4. What is risky about including user identifiers in a feature array?
5. What problem can an `object` dtype hide?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: fixed column order, numeric values, updated feature tuple
END

TASK 2
BEGIN
  CONSIDER: privacy, identity, unnecessary model signal, data minimization
END

TASK 3
BEGIN
  CONSIDER: required keys, clear error, row number, no silent default
END

TASK 4
BEGIN
  CONSIDER: zip feature names with first row values
END

TASK 5
BEGIN
  CONSIDER: measurements, ratios, Decimal for money-like values
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [NumPy absolute beginner guide](https://numpy.org/doc/stable/user/absolute_beginners.html)
- [NumPy `ndarray` reference](https://numpy.org/doc/stable/reference/arrays.ndarray.html)

## 🧭 Takeaways

- Arrays are compact numeric structures, not full data dictionaries.
- Shape and dtype are basic safety checks, not optional trivia.
- Feature names are part of the project contract.
- Privacy-sensitive identifiers should stay out of model-ready arrays unless there is a strong, reviewed reason.
