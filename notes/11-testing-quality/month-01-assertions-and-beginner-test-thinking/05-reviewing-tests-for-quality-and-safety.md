# Reviewing Tests For Quality And Safety

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Review beginner tests for clarity and usefulness.
- Spot tests that are too broad, brittle, or unsafe.
- Keep test data fictional and privacy-aware.
- Explain why deterministic tests are more trustworthy.
- Improve tests without making them clever.

## 🧠 Layman Explanation

Writing tests is not enough. You also need to ask whether the tests are good witnesses. A good witness is clear, focused, and reliable. A weak witness is vague, noisy, and easily confused by unrelated details.

A test should fail when the behavior is wrong. It should not fail because today's time changed, a real service was unavailable, a private file was missing, or a printed sentence had one extra space that did not matter.

> Key mental model: a useful test protects behavior without becoming another source of chaos.

## 🌍 Why This Matters

Teams rely on tests to decide whether a change is safe. If tests are flaky, unsafe, or unclear, developers stop trusting them. Beginners can avoid this early by keeping examples deterministic, local, fictional, and focused on behavior.

| Risk | Weak Test | Better Test |
|---|---|---|
| Flaky data | Uses current clock directly | Passes the date as an argument |
| Privacy | Uses real customer names | Uses fictional records |
| Scope | Checks five rules at once | One behavior per check |
| Brittleness | Checks decoration text | Checks meaningful returned value |
| Safety | Calls a real external service | Uses local fake data |

## 📚 Concept Walkthrough

Test review is code review for expectations. You are checking whether the test would help a future maintainer.

| Review Question | Why It Helps |
|---|---|
| What behavior is being protected? | Prevents vague checks |
| Can the expected value be explained? | Prevents magic numbers |
| Is the test deterministic? | Prevents flaky failures |
| Is the data fictional? | Protects privacy |
| Is the test too clever? | Keeps beginner code maintainable |

## 💻 Code Example: Deterministic Status Summary

Save this as `status_summary_tests.py`.

```python
def summarize_status(open_count: int, blocked_count: int) -> str:
    if open_count < 0 or blocked_count < 0:
        raise ValueError("counts cannot be negative")
    if blocked_count > open_count:
        raise ValueError("blocked count cannot exceed open count")
    if open_count == 0:
        return "No open work"
    if blocked_count == 0:
        return f"{open_count} open, none blocked"
    return f"{open_count} open, {blocked_count} blocked"


def assert_raises(expected_error: type[Exception], function, *args) -> None:
    try:
        function(*args)
    except expected_error:
        return
    except Exception as error:
        raise AssertionError(f"expected {expected_error.__name__}, got {type(error).__name__}") from error
    raise AssertionError(f"expected {expected_error.__name__}, but no error was raised")


def run_checks() -> None:
    assert summarize_status(0, 0) == "No open work"
    assert summarize_status(3, 0) == "3 open, none blocked"
    assert summarize_status(5, 2) == "5 open, 2 blocked"
    assert_raises(ValueError, summarize_status, -1, 0)
    assert_raises(ValueError, summarize_status, 2, 3)


if __name__ == "__main__":
    run_checks()
    print("Status summary checks passed.")
```

This test data is fictional and deterministic. It does not depend on a real ticket system, current time, network access, or private files.

## ⚠️ Common Mistakes

- Using real customer, patient, student, or employee data.
- Depending on the current date when a fixed value would work.
- Testing several unrelated behaviors in one assertion.
- Checking formatting details that users never rely on.
- Making helper code harder to read than the code being tested.

## 💡 Reminder

Tests are part of the product's safety system; review them with the same seriousness as production code.

## 🧼 Clean-Code Lens

- Use fictional sample data.
- Keep one main behavior per check.
- Make expected values easy to explain.
- Avoid network, shell, and real filesystem dependencies in beginner tests.
- Prefer simple helper functions over clever test machinery.

## 🧪 Practice Tasks

1. Review three assertions and write the behavior each protects.
2. Replace one real-looking name or email with fictional data.
3. Change one clock-dependent check into a check with an explicit date argument.
4. Split one broad assertion group into smaller checks.
5. Explain when checking exact text is appropriate and when it is brittle.

## ✅ Knowledge Check

1. What makes a test deterministic?
2. Why should beginner tests avoid real private data?
3. What is a flaky test?
4. Why is one behavior per check easier to debug?
5. Why can testing decoration text be brittle?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  INCLUDE: behavior name, fictional data, explicit input, smaller checks
  WATCH: private data, current clock, unrelated formatting
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: same input same result, privacy, unreliable failure, isolation, user-relevant output
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest organizing test code](https://docs.python.org/3.14/library/unittest.html#organizing-test-code)
- [Official Python 3.14 documentation: unittest command-line interface](https://docs.python.org/3.14/library/unittest.html#command-line-interface)
- [Official Python 3.14 documentation: datetime](https://docs.python.org/3.14/library/datetime.html)

## 🧭 Takeaways

- Tests need review, not just writing.
- Deterministic tests build trust.
- Fictional local data is the right default for beginner lessons.
- Clear tests make future changes safer.
