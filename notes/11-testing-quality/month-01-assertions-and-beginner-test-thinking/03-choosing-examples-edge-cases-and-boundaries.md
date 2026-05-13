# Choosing Examples, Edge Cases, And Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose normal examples, boundaries, and invalid inputs.
- Explain why one passing test is not enough.
- Test behavior near limits.
- Check exceptions without a full testing framework.
- Design beginner tests that reveal real mistakes.

## 🧠 Layman Explanation

Testing only one normal example is like checking a bridge by walking across it on a sunny day with no weight. It tells you something, but not enough. Good beginner tests include the obvious path, the edges, and the cases that should be rejected.

An edge case is a situation near a limit: zero items, the maximum allowed length, an empty string, the first day, the last day, or a value just outside the allowed range.

> Key mental model: a useful test set checks the middle, the edges, and the "do not allow this" cases.

## 🌍 Why This Matters

Professional defects often appear at boundaries. A discount works for 10 percent but fails at 0 percent. A code works with `"ABC"` but fails with spaces. A rating accepts 5 but accidentally accepts 6. Testing boundaries teaches learners to think like maintainers.

| Case Type | Example | Why It Matters |
|---|---|---|
| Normal | rating `4` | proves common behavior |
| Lower boundary | rating `1` | proves minimum allowed value |
| Upper boundary | rating `5` | proves maximum allowed value |
| Below boundary | rating `0` | proves invalid low value is rejected |
| Above boundary | rating `6` | proves invalid high value is rejected |

## 📚 Concept Walkthrough

You can test exceptions with a small helper that expects a specific exception type. This is not a replacement for `unittest`, but it helps beginners understand the idea before using `assertRaises()` in the next month.

| Testing Question | Example Check |
|---|---|
| What should work normally? | `assert score_label(3) == "Average"` |
| What is the smallest allowed value? | `assert score_label(1) == "Poor"` |
| What is the largest allowed value? | `assert score_label(5) == "Excellent"` |
| What should be rejected? | expect `ValueError` for `0` and `6` |
| What should never be silently guessed? | blank or unknown values |

## 💻 Code Example: Rating Boundaries

Save this as `rating_boundaries.py`.

```python
def score_label(score: int) -> str:
    if not 1 <= score <= 5:
        raise ValueError("score must be between 1 and 5")

    labels = {
        1: "Poor",
        2: "Needs review",
        3: "Average",
        4: "Strong",
        5: "Excellent",
    }
    return labels[score]


def assert_raises(expected_error: type[Exception], function, *args) -> None:
    try:
        function(*args)
    except expected_error:
        return
    except Exception as error:
        raise AssertionError(f"expected {expected_error.__name__}, got {type(error).__name__}") from error
    raise AssertionError(f"expected {expected_error.__name__}, but no error was raised")


def run_checks() -> None:
    assert score_label(1) == "Poor"
    assert score_label(3) == "Average"
    assert score_label(5) == "Excellent"
    assert_raises(ValueError, score_label, 0)
    assert_raises(ValueError, score_label, 6)


if __name__ == "__main__":
    run_checks()
    print("Rating boundary checks passed.")
```

This code uses a helper so invalid examples are checked intentionally. A test should not pass simply because it crashed somewhere unexpected.

## ⚠️ Common Mistakes

- Testing only one middle value.
- Forgetting the exact minimum and maximum.
- Testing invalid input by reading a traceback manually.
- Accepting a wrong exception type.
- Making tests depend on the order of a dictionary or unrelated display detail.

## 💡 Reminder

For every rule with a limit, test the limit and one value outside the limit.

## 🧼 Clean-Code Lens

- Name the rule before choosing test cases.
- Keep boundary values visible in the test.
- Reject invalid values with clear exceptions.
- Do not hide unexpected exceptions.
- Keep helper functions small enough to inspect.

## 🧪 Practice Tasks

1. Write a `validate_percent(percent)` function that accepts 0 through 100.
2. Add checks for 0, 50, and 100.
3. Add invalid checks for -1 and 101.
4. Write a sentence explaining why 0 is valid but -1 is not.
5. Add one check for a non-integer if your function is meant to reject it.

## ✅ Knowledge Check

1. What is an edge case?
2. Why is one normal example not enough?
3. What should a test do when the code raises the wrong exception type?
4. Why are boundaries important in validation code?
5. How do invalid-input tests improve security habits?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  INCLUDE: normal value, lower boundary, upper boundary, below boundary, above boundary
  WATCH: wrong exception type, silent acceptance
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: limit, coverage of behavior, unexpected exception, validation, reject unsafe input
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Official Python 3.14 documentation: the assert statement](https://docs.python.org/3.14/reference/simple_stmts.html#the-assert-statement)
- [Official Python 3.14 documentation: unittest assertRaises](https://docs.python.org/3.14/library/unittest.html#unittest.TestCase.assertRaises)

## 🧭 Takeaways

- Good tests include normal, boundary, and invalid cases.
- Invalid cases should be checked intentionally.
- Boundary tests catch mistakes that happy-path checks miss.
- Testing rejected input is part of secure, stable engineering.
