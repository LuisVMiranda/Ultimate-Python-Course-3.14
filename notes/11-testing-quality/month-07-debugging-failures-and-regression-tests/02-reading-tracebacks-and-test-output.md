# Reading Tracebacks And Test Output

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Read a Python traceback from the failing line back to the calling context.
- Use test output to separate symptoms from causes.
- Improve failure messages without leaking private data.
- Use Python 3.14 test-runner output as a debugging aid.

## 🧠 Layman Explanation

A traceback is a breadcrumb trail. It tells you where Python was when the error happened and which calls led there. Beginners often read only the last line. Professionals read the last line first, then walk upward to understand how the program got there.

Test output is similar. It tells you which expectation failed and what the program actually returned.

> Key mental model: the last line names the crash; the stack above it explains the trip.

## 🌍 Why This Matters

CI failures, local test failures, and production error logs all require traceback literacy. A developer who can read failure output calmly saves the team from guesswork.

Python 3.14 continues to improve standard test tooling, including `unittest` output behavior. Still, the habit stays the same: find the failing assertion, inspect the compared values, and trace the call path.

## 📚 Concept Walkthrough

| Output Piece | What It Tells You | How To Use It |
|---|---|---|
| Exception type | The category of failure | `ValueError` often means bad input; `AssertionError` means a test expectation failed. |
| Exception message | The specific complaint | Make it useful but not private. |
| File and line | Where Python was executing | Open that exact line before guessing. |
| Assertion diff | Expected versus actual | Check both values; the expected value can be wrong too. |
| Test name | The behavior being checked | Good names turn output into documentation. |

When failure output includes local variables, paths, or messages, review it before sharing. Logs and CI artifacts can accidentally expose usernames, folder names, tokens, or customer-like data.

## 💻 Code Example

Save this as `traceback_reading_example.py` and run it with `python traceback_reading_example.py`.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ImportRow:
    row_number: int
    email: str
    priority: str


def normalize_priority(priority: str) -> str:
    normalized = priority.strip().lower()
    aliases = {"critical": "urgent", "high": "urgent", "normal": "normal"}
    if normalized not in aliases:
        raise ValueError("priority must be critical, high, or normal")
    return aliases[normalized]


def summarize_row(row: ImportRow) -> str:
    if "@" not in row.email:
        raise ValueError(f"row {row.row_number}: email is invalid")
    return f"row={row.row_number};priority={normalize_priority(row.priority)}"


def test_summarizes_high_priority_row() -> None:
    row = ImportRow(row_number=7, email="learner@example.test", priority=" HIGH ")

    assert summarize_row(row) == "row=7;priority=urgent"


def test_error_message_names_row_without_echoing_email() -> None:
    import pytest

    row = ImportRow(row_number=8, email="not-an-email", priority="normal")

    with pytest.raises(ValueError, match="row 8: email is invalid") as error:
        summarize_row(row)

    assert "not-an-email" not in str(error.value)


def test_priority_error_is_specific() -> None:
    import pytest

    with pytest.raises(ValueError, match="priority must"):
        normalize_priority("immediate")


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__]))
```

The tests show two debugging habits: assert the successful path, and assert that error messages are useful without echoing raw private-like input.

## ⚠️ Common Mistakes

- Reading only the first line of a traceback and missing the actual exception.
- Assuming the production code is wrong when the test expectation may be stale.
- Printing raw imported rows into failure messages.
- Making exception messages so vague that nobody can debug them.
- Sharing CI output without checking for private paths or values.

## 💡 Reminder

Read failure output like evidence. It is not a personal insult and not a command to panic.

## 🧼 Clean-Code Lens

- Name tests after behavior, not implementation details.
- Put row numbers or stable identifiers in errors instead of raw private values.
- Keep normalization functions small enough to inspect quickly.
- Use explicit exception types and focused messages.
- Prefer assertions that show clear expected-versus-actual differences.

## 🧪 Practice Tasks

1. Add a test for `"critical"` priority.
2. Add a test proving the invalid priority message does not echo the bad input.
3. Change one expected value intentionally, run the test, and read the failure diff.
4. Write a short note describing the exception type, message, and failing line.
5. Decide what information is safe to include in a shared CI log.

## ✅ Knowledge Check

1. What does the last line of a traceback usually tell you?
2. Why should you walk upward through the traceback?
3. Why does the email validation message include the row number but not the email?
4. What should you check when an assertion diff appears?
5. Why are behavior-focused test names useful during debugging?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: exception type, message, immediate failure
END

CHECK 2
BEGIN
  KEYWORDS: call path, context, source line
END

CHECK 3
BEGIN
  KEYWORDS: useful locator, privacy, avoid raw input
END

CHECK 4
BEGIN
  KEYWORDS: expected, actual, stale test possibility
END

CHECK 5
BEGIN
  KEYWORDS: intent, readable reports, faster triage
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: traceback](https://docs.python.org/3.14/library/traceback.html)
- [Official Python 3.14 documentation: unittest command-line interface](https://docs.python.org/3.14/library/unittest.html#command-line-interface)
- [Official pytest documentation: assertion introspection](https://docs.pytest.org/en/stable/how-to/assert.html)

## 🧭 Takeaways

- Tracebacks describe both the error and the path to it.
- Good test output reduces guessing.
- Useful failure messages do not need to expose private input.
- The expected value in a failing test deserves review too.
