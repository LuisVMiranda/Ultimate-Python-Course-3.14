# Writing Regression Tests Before Fixes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a regression is in plain language.
- Write a test that would fail on the old bug.
- Fix the behavior only after the test captures it.
- Keep regression tests specific enough to be useful later.

## 🧠 Layman Explanation

A regression is an old problem coming back. It is like repairing a door lock and then checking, every night, that the door still locks. The check is not there because you expect failure every time. It is there because the failure mattered once.

A regression test records the bug as a permanent lesson for the codebase.

> Key mental model: a regression test is a scar that teaches the code what not to do again.

## 🌍 Why This Matters

Professional teams rarely have time to manually remember every past bug. New features, refactors, dependency updates, and cleanup work can accidentally reopen old failures.

Regression tests make past incidents visible. They turn "remember not to break this" into executable evidence.

## 📚 Concept Walkthrough

| Regression Habit | Purpose | Example |
|---|---|---|
| Name the bug behavior | Preserve intent | `test_blank_status_is_rejected()` |
| Start with the failing case | Prove the bug exists | The old code would accept blank status. |
| Fix the smallest cause | Avoid accidental rewrites | Normalize and validate before saving. |
| Keep the test | Protect future changes | Run it with the suite. |
| Add context if needed | Help reviewers understand risk | Mention user-visible report or privacy rule. |

The test should describe behavior, not internal implementation. If the implementation changes but the user-visible bug remains fixed, the test should still make sense.

## 💻 Code Example

Save this as `regression_before_fix_example.py` and run it with `python regression_before_fix_example.py`.

```python
from __future__ import annotations


def parse_status_update(raw_line: str) -> tuple[str, str]:
    parts = [part.strip() for part in raw_line.split(",", maxsplit=1)]
    if len(parts) != 2:
        raise ValueError("status update must contain ticket id and status")

    ticket_id, status = parts
    if not ticket_id:
        raise ValueError("ticket id is required")
    if not status:
        raise ValueError("status is required")

    normalized_status = status.lower().replace(" ", "-")
    allowed = {"new", "in-progress", "blocked", "resolved"}
    if normalized_status not in allowed:
        raise ValueError("status is not recognized")
    return ticket_id, normalized_status


def test_regression_blank_status_is_rejected() -> None:
    import pytest

    with pytest.raises(ValueError, match="status is required"):
        parse_status_update("T-200,   ")


def test_regression_status_with_spaces_is_normalized() -> None:
    assert parse_status_update("T-201, In Progress") == ("T-201", "in-progress")


def test_unknown_status_is_rejected() -> None:
    import pytest

    with pytest.raises(ValueError, match="not recognized"):
        parse_status_update("T-202, waiting")


def test_missing_comma_is_rejected() -> None:
    import pytest

    with pytest.raises(ValueError, match="must contain"):
        parse_status_update("T-203 resolved")


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__]))
```

In a real debugging session, `test_regression_blank_status_is_rejected()` would be written first and fail against the old code. After the fix, it stays in the suite.

## ⚠️ Common Mistakes

- Writing a broad test called `test_bug_fixed()` with no clear behavior.
- Deleting the regression test after the patch is accepted.
- Testing only the exact string from the incident and missing the rule.
- Fixing by special-casing one input instead of handling the category.
- Using real incident data instead of fictional equivalent data.

## 💡 Reminder

A regression test is not revenge against a bug. It is documentation with teeth.

## 🧼 Clean-Code Lens

- Put the old failure in the test name.
- Assert the rule, not just one magic value.
- Keep parsing, normalization, and validation easy to inspect.
- Use specific `ValueError` messages without echoing private input.
- Add only the tests needed to protect the behavior.

## 🧪 Practice Tasks

1. Add a regression test for a missing ticket ID.
2. Add a regression test for uppercase `"BLOCKED"`.
3. Write a short bug note: old behavior, expected behavior, fixed behavior.
4. Explain why `"waiting"` should fail instead of being silently accepted.
5. Refactor the allowed statuses into a constant and rerun the tests.

## ✅ Knowledge Check

1. What is a regression?
2. Why should the regression test be written before or alongside the fix?
3. What makes a regression test name useful?
4. Why is special-casing one incident value risky?
5. Why should the test stay after the bug is fixed?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: old bug returns, behavior breaks again
END

CHECK 2
BEGIN
  KEYWORDS: proves bug, protects fix, avoids guessing
END

CHECK 3
BEGIN
  KEYWORDS: behavior, scenario, expected rule
END

CHECK 4
BEGIN
  KEYWORDS: category, hidden variants, brittle patch
END

CHECK 5
BEGIN
  KEYWORDS: future changes, executable memory, confidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Official pytest documentation: expected exceptions](https://docs.pytest.org/en/stable/how-to/assert.html#assertions-about-expected-exceptions)

## 🧭 Takeaways

- A regression test records a past failure.
- The test should fail on the old bug and pass after the fix.
- Good regression tests describe rules, not vague bug numbers.
- Keep private incident data out of test files.
