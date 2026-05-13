# Reproducing Failures Before Fixing

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why a bug must be repeatable before it is safely fixed.
- Convert a vague bug report into a concrete failing example.
- Preserve bug inputs as fictional, privacy-safe test data.
- Avoid changing several things before you know what is broken.

## 🧠 Layman Explanation

Debugging is like finding a leak in a pipe. If water only appears sometimes and you cannot make it happen again, you do not know whether your repair worked. A reproducible failure is the controlled drip that lets you test the repair.

In software, reproduction means you can run the same input and see the same wrong behavior. Only then can you fix the code with confidence.

> Key mental model: do not fix the fog; first turn the bug into a small, repeatable fact.

## 🌍 Why This Matters

Real teams receive bug reports from users, support agents, logs, CI systems, and code reviews. The first professional move is not to rewrite the feature. It is to capture the exact behavior that failed.

Good reproduction protects time. It prevents random changes, proves that the bug is real, and gives the team a test that can protect the fix later.

## 📚 Concept Walkthrough

| Debugging Step | Plain Meaning | Professional Habit |
|---|---|---|
| Bug report | A claim that something went wrong | Treat it as a clue, not proof of cause. |
| Reproduction | A way to make the bug happen again | Use small fictional inputs when possible. |
| Expected result | What should have happened | Write it down before editing code. |
| Actual result | What did happen | Keep it concrete and observable. |
| Regression test | A test that guards against the old bug | Keep it after the fix. |

Reproduction should avoid private data. If the real failure used a customer name, token, address, or account number, replace it with a fictional value that still triggers the same behavior.

## 💻 Code Example

Save this as `reproduce_failure_example.py` and run it with `python reproduce_failure_example.py`.

```python
from __future__ import annotations


def normalize_status(raw_status: str) -> str:
    status = raw_status.strip().lower().replace(" ", "-")
    allowed = {"new", "in-progress", "blocked", "resolved"}
    if status not in allowed:
        raise ValueError(f"unknown status: {raw_status!r}")
    return status


def build_ticket_label(ticket_id: str, raw_status: str) -> str:
    if not ticket_id.strip():
        raise ValueError("ticket_id is required")
    return f"{ticket_id.strip()}:{normalize_status(raw_status)}"


def test_reproduces_status_with_extra_spaces() -> None:
    assert build_ticket_label("T-100", " In Progress ") == "T-100:in-progress"


def test_rejects_blank_status() -> None:
    import pytest

    with pytest.raises(ValueError, match="unknown status"):
        build_ticket_label("T-101", "   ")


def test_rejects_blank_ticket_id() -> None:
    import pytest

    with pytest.raises(ValueError, match="ticket_id"):
        build_ticket_label("   ", "new")


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__]))
```

The first test is the reproduced bug shape: a status entered with human spacing should still normalize correctly. The production function is small enough that the behavior is easy to inspect.

## ⚠️ Common Mistakes

- Fixing code before writing down the expected and actual result.
- Copying real customer data into a test file.
- Reproducing the whole application when one function would prove the bug.
- Changing validation, formatting, and storage all at once.
- Deleting the reproduction test after the fix passes.

## 💡 Reminder

A reproduction is not a full investigation. It is the smallest reliable doorway into the bug.

## 🧼 Clean-Code Lens

- Use one test name that describes the failure in business language.
- Keep bug inputs fictional but behaviorally accurate.
- Separate normalization from label formatting.
- Raise specific exceptions for invalid values.
- Avoid broad random data while you are trying to make one failure repeat.

## 🧪 Practice Tasks

1. Add a reproduction for a status entered as `"BLOCKED"`.
2. Add a reproduction for `"resolved "` with trailing whitespace.
3. Write a one-sentence expected-versus-actual note for the whitespace bug.
4. Replace the ticket IDs with your own fictional IDs.
5. Explain why this example does not need a database to reproduce the bug.

## ✅ Knowledge Check

1. What does it mean to reproduce a failure?
2. Why should private customer data be replaced before writing a test?
3. Why is `normalize_status()` separate from `build_ticket_label()`?
4. What is the risk of editing several areas before reproducing the bug?
5. Why should the reproduction stay after the fix?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: same input, same wrong behavior, repeatable
END

CHECK 2
BEGIN
  KEYWORDS: privacy, fictional equivalent, same bug shape
END

CHECK 3
BEGIN
  KEYWORDS: focused behavior, easier test, separation
END

CHECK 4
BEGIN
  KEYWORDS: guessing, hidden cause, unverified fix
END

CHECK 5
BEGIN
  KEYWORDS: regression protection, future changes, confidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Official pytest documentation: assertions](https://docs.pytest.org/en/stable/how-to/assert.html)

## 🧭 Takeaways

- Reproduce before fixing.
- Keep reproduction data fictional and safe.
- Write the expected behavior before editing production code.
- A good regression test starts as a good reproduction.
