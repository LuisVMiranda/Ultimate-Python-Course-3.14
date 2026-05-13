# From Unittest To Pytest-Style Tests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain pytest-style tests in everyday language.
- Write simple test functions with plain `assert` statements.
- Use `pytest.raises()` for expected exceptions.
- Compare pytest-style tests with `unittest.TestCase` tests.
- Keep beginner pytest examples focused, safe, and readable.

## 🧠 Layman Explanation

In `unittest`, you usually write a class and call assertion methods such as `self.assertEqual()`. In pytest-style tests, you often write regular functions whose names start with `test_`, then use normal Python `assert` statements.

The core idea is not "pytest is magic." The core idea is that your test should read like a small claim about behavior.

> Key mental model: a pytest-style test is a regular Python function that makes one clear promise executable.

## 🌍 Why This Matters

Many Python teams use pytest because it keeps common tests compact. You will still need the discipline from `unittest`: precise cases, independent tests, useful names, safe data, and deterministic behavior. Pytest does not replace testing judgment. It gives you a lighter way to express that judgment.

| Testing Need | `unittest` Style | pytest-Style |
|---|---|---|
| Basic equality | `self.assertEqual(actual, expected)` | `assert actual == expected` |
| Expected exception | `with self.assertRaises(ValueError):` | `with pytest.raises(ValueError):` |
| Grouping setup | `setUp()` methods | fixtures |
| Multiple scenarios | repeated methods or loops | parametrized tests |

## 📚 Concept Walkthrough

Pytest discovers tests whose names match common test patterns, such as files named `test_*.py` and functions named `test_*`. A simple pytest-style test has three parts:

| Part | Plain Meaning | Example |
|---|---|---|
| Arrange | prepare the input | `raw = " high "` |
| Act | call the behavior | `actual = normalize_priority(raw)` |
| Assert | check the promise | `assert actual == "High"` |

The plain `assert` statement is still Python syntax. Pytest improves failure reports by showing the compared values.

## 💻 Code Example: First Pytest-Style Checks

Save this as `test_priority_rules.py`. Run it with `python test_priority_rules.py` or with `pytest test_priority_rules.py`.

```python
from __future__ import annotations

import pytest


ALLOWED_PRIORITIES = {"Low", "Normal", "High"}


def normalize_priority(raw_priority: str) -> str:
    cleaned = raw_priority.strip().title()
    if cleaned not in ALLOWED_PRIORITIES:
        raise ValueError("priority must be Low, Normal, or High")
    return cleaned


def needs_review(priority: str, wait_days: int) -> bool:
    if wait_days < 0:
        raise ValueError("wait days cannot be negative")
    cleaned_priority = normalize_priority(priority)
    return cleaned_priority == "High" and wait_days >= 2


def test_normalizes_priority_text() -> None:
    assert normalize_priority(" high ") == "High"


def test_rejects_unknown_priority() -> None:
    with pytest.raises(ValueError, match="priority must be"):
        normalize_priority("urgent")


def test_marks_slow_high_priority_ticket_for_review() -> None:
    assert needs_review("high", 2) is True


def test_keeps_fast_high_priority_ticket_on_track() -> None:
    assert needs_review("High", 1) is False


def test_rejects_negative_wait_days() -> None:
    with pytest.raises(ValueError, match="cannot be negative"):
        needs_review("Normal", -1)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

This example uses fictional support-ticket data. It does not read files, call networks, use real customer records, or mutate machine state.

## ⚠️ Common Mistakes

- Thinking pytest-style tests require less care because they use less syntax.
- Writing vague names like `test_works()` instead of behavior-focused names.
- Testing implementation details instead of public behavior.
- Forgetting invalid cases because the happy path is shorter.
- Using real names, emails, tokens, or customer data in example tests.

## 💡 Reminder

Short syntax is only valuable when the test still says exactly what behavior matters.

## 🧼 Clean-Code Lens

- Keep production functions separate from tests even when learning in one file.
- Prefer one behavior per test function.
- Use expected exception checks for invalid input.
- Keep test data fictional and small.
- Let clear names do more work than comments.

## 🧪 Practice Tasks

1. Add a test for `" low "` normalizing to `"Low"`.
2. Add a test proving `"Normal"` with five wait days does not use the high-priority rule.
3. Add one invalid-priority example with a different bad value.
4. Rename one test so it describes the business rule more clearly.
5. Write a short note comparing one pytest test to one `unittest.TestCase` method.

## ✅ Knowledge Check

1. What naming pattern lets pytest discover a test function?
2. Why does this lesson still use `pytest.raises()` instead of a plain `try` block?
3. What is the difference between testing a behavior and testing an implementation detail?
4. Why should the sample ticket data stay fictional?
5. What does pytest add to a normal Python `assert` failure report?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: low priority case, normal priority case, invalid input case
  RENAME: behavior-focused test name
  COMPARE: class method versus plain test function
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: test_ prefix, expected exception context, public promise, privacy, assertion introspection
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: assert statement](https://docs.python.org/3.14/reference/simple_stmts.html#the-assert-statement)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official pytest documentation: how to write and report assertions](https://docs.pytest.org/en/stable/how-to/assert.html)
- [Official pytest documentation: API reference for raises](https://docs.pytest.org/en/stable/reference/reference.html#pytest-raises)

## 🧭 Takeaways

- pytest-style tests are regular functions with executable claims.
- Plain `assert` statements can be readable when the behavior is clear.
- `pytest.raises()` is the pytest-style tool for expected exceptions.
- The same professional testing habits still matter: isolation, clarity, safety, and realistic examples.
