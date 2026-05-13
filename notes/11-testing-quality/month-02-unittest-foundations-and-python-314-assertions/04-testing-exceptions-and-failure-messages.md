# Testing Exceptions And Failure Messages

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test expected exceptions with `assertRaises`.
- Check exception messages without exposing private data.
- Explain the difference between invalid input and a broken test.
- Improve failure messages by testing one rule at a time.
- Keep validation behavior explicit in production code.

## 🧠 Layman Explanation

Some tests should prove that code says "no." If a program accepts a blank ticket owner, a negative quantity, or an unknown status, the problem is not that the test is too strict. The problem is that the program is allowing bad data through.

`assertRaises` is the clean way to say: "this input should be rejected."

> Key mental model: exception tests protect the boundaries where bad data tries to enter.

## 🌍 Why This Matters

Professional systems fail when invalid data is quietly accepted. Good tests prove that validation rules are enforced and that error messages are useful without leaking private values.

| Boundary | Good Test Question |
|---|---|
| Blank required field | Does the function reject it? |
| Unknown status | Does the function preserve controlled vocabulary? |
| Negative quantity | Does the function stop impossible values? |
| Private input | Does the message avoid echoing sensitive details? |

## 📚 Concept Walkthrough

There are two common exception-testing styles in `unittest`:

| Style | Use |
|---|---|
| `with self.assertRaises(ValueError):` | Confirm the type of expected exception. |
| `with self.assertRaisesRegex(ValueError, "message part"):` | Confirm type and useful message text. |

Use message checks when the message is part of the user or developer experience. Avoid matching the entire message if a smaller stable phrase communicates the rule.

## 💻 Code Example: Testing Rejections Clearly

```python
from __future__ import annotations

import unittest


def calculate_priority_score(priority: str, customer_wait_days: int) -> int:
    cleaned_priority = priority.strip().title()
    base_scores = {"Low": 1, "Normal": 3, "High": 5}
    if cleaned_priority not in base_scores:
        raise ValueError("priority must be Low, Normal, or High")
    if customer_wait_days < 0:
        raise ValueError("customer wait days cannot be negative")
    if customer_wait_days > 30:
        raise ValueError("customer wait days is outside the review window")
    return base_scores[cleaned_priority] + min(customer_wait_days, 5)


class PriorityScoreExceptionTests(unittest.TestCase):
    def test_scores_valid_priority(self) -> None:
        self.assertEqual(calculate_priority_score("high", 2), 7)

    def test_rejects_unknown_priority(self) -> None:
        with self.assertRaisesRegex(ValueError, "priority must be"):
            calculate_priority_score("urgent", 2)

    def test_rejects_negative_wait_days(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            calculate_priority_score("Normal", -1)

    def test_rejects_outside_review_window(self) -> None:
        with self.assertRaisesRegex(ValueError, "outside the review window"):
            calculate_priority_score("Low", 45)


if __name__ == "__main__":
    unittest.main()
```

The messages explain the rule without printing a customer's name, account, email, token, or raw private ticket text.

## ⚠️ Common Mistakes

- Testing only happy paths.
- Catching every exception type with `Exception`.
- Matching a huge error message that changes often.
- Echoing private input in validation messages.
- Treating invalid data as a default value instead of rejecting it.

## 💡 Reminder

An exception test is successful when it proves the boundary is intentional.

## 🧼 Clean-Code Lens

- Raise specific built-in exceptions for beginner examples.
- Keep validation close to the input boundary.
- Test one invalid rule per method.
- Keep error messages stable, short, and privacy-safe.
- Use `assertRaisesRegex` only for meaningful message contracts.

## 🧪 Practice Tasks

1. Add a test for a valid `"Low"` priority with zero wait days.
2. Add an invalid blank-priority test.
3. Change one exception message and update only the relevant test.
4. Add a comment explaining why the test does not include real customer text.
5. Write a review note naming which invalid cases are not covered yet.

## ✅ Knowledge Check

1. What does `assertRaises` prove?
2. When is `assertRaisesRegex` useful?
3. Why should tests avoid catching broad `Exception` for expected validation?
4. Why should error messages avoid echoing private input?
5. Why is one invalid rule per test easier to debug?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: valid low case, blank priority case, focused message update
  REVIEW: privacy, uncovered invalid inputs
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: expected rejection, message contract, specific exception, privacy, focused failure
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest assertRaises](https://docs.python.org/3.14/library/unittest.html#unittest.TestCase.assertRaises)
- [Official Python 3.14 documentation: built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Official Python 3.14 documentation: re](https://docs.python.org/3.14/library/re.html)

## 🧭 Takeaways

- Good tests check valid and invalid behavior.
- `assertRaises` documents expected rejection.
- Error-message checks should be stable and privacy-aware.
- Focused exception tests make validation bugs easier to diagnose.
