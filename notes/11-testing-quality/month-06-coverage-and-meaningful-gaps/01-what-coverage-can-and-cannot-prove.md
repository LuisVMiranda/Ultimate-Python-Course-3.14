# What Coverage Can And Cannot Prove

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain code coverage in everyday language.
- Describe what a coverage report can and cannot prove.
- Separate "this line ran" from "this behavior is correct."
- Review a small test suite for meaningful missing checks.

## 🧠 Layman Explanation

Code coverage is like a map that highlights roads your test car drove over. A highlighted road tells you the car visited that street. It does not tell you the driver looked both ways, obeyed the speed limit, or reached the correct destination.

In Python testing, coverage tools watch which lines of code run while tests execute. That helps you notice forgotten code paths, but it cannot judge whether your assertions are strong.

> Key mental model: coverage tells you where tests traveled; assertions tell you what they proved.

## 🌍 Why This Matters

Professional teams use coverage reports during code review, CI pipelines, refactors, and bug investigations. A report can reveal that a validation branch, exception path, or high-risk workflow has no test evidence.

The danger is vanity coverage. A suite can execute many lines while checking almost nothing. Good engineers use coverage as a question generator: "What behavior is missing from our tests?"

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Use |
|---|---|---|
| Line coverage | Which executable lines ran during tests | Finds obviously unvisited code |
| Branch coverage | Which decision outcomes ran | Finds missing `if`/`else` paths |
| Assertion quality | What the test actually checks | Separates useful tests from smoke tests |
| Meaningful gap | Untested behavior that could hurt users | Guides test priorities |

Coverage is most useful when paired with code reading. A report can point at an untested line, but a human still decides whether that line is risky, unreachable, or already checked through another path.

## 💻 Code Example

This example has tests that run the main path, but the error path is still missing.

```python
from __future__ import annotations


def calculate_refund(amount_paid: float, cancellation_days: int) -> float:
    if amount_paid < 0:
        raise ValueError("amount_paid cannot be negative")
    if cancellation_days < 0:
        raise ValueError("cancellation_days cannot be negative")
    if cancellation_days >= 7:
        return round(amount_paid, 2)
    if cancellation_days >= 2:
        return round(amount_paid * 0.50, 2)
    return 0.0


def test_full_refund_window() -> None:
    assert calculate_refund(120.0, 8) == 120.0


def test_partial_refund_window() -> None:
    assert calculate_refund(120.0, 3) == 60.0


def test_no_refund_window() -> None:
    assert calculate_refund(120.0, 1) == 0.0
```

If you run this file with pytest, all tests pass. A coverage report would still reveal that negative input validation did not run. That does not mean the implementation is wrong; it means the suite has not proved that behavior.

```bash
python -m coverage run -m pytest test_refunds.py
python -m coverage report -m
```

## ⚠️ Common Mistakes

- Treating 100 percent coverage as proof that the program has no bugs.
- Writing tests that execute code but make weak assertions.
- Ignoring error paths because the happy path feels more common.
- Adding tests only to raise a percentage instead of reducing real risk.
- Publishing coverage reports that expose private local paths or project names.

## 💡 Reminder

Use coverage to find where to ask better questions, not to declare that testing is finished.

## 🧼 Clean-Code Lens

- Keep functions small so missing paths are easy to see.
- Name tests after behavior, not implementation details.
- Add assertions that check outputs, errors, and important side effects.
- Review validation paths separately from happy paths.
- Keep reports local unless you intentionally sanitize them for sharing.

## 🧪 Practice Tasks

1. Add a test for negative `amount_paid`.
2. Add a test for negative `cancellation_days`.
3. Explain why the three existing tests are useful but incomplete.
4. Identify one input boundary around `cancellation_days`.
5. Write a review comment describing the missing risk without mentioning only the coverage percentage.

## ✅ Knowledge Check

1. What does line coverage show?
2. Why can a high coverage number still hide weak tests?
3. Which behavior is missing from the example tests?
4. Why should coverage reports be reviewed before publishing?
5. What is the difference between executing a line and proving behavior?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: executable lines, ran during tests
END

CHECK 2
BEGIN
  KEYWORDS: weak assertions, missing edge cases, branch gaps
END

CHECK 3
BEGIN
  KEYWORDS: negative amount, negative days, ValueError
END

CHECK 4
BEGIN
  KEYWORDS: local paths, private names, sanitized reports
END

CHECK 5
BEGIN
  KEYWORDS: line ran, assertion, expected result, failure path
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: trace](https://docs.python.org/3.14/library/trace.html)
- [Coverage.py documentation: measuring code coverage](https://coverage.readthedocs.io/)
- [Official pytest documentation: assertions](https://docs.pytest.org/en/stable/how-to/assert.html)

## 🧭 Takeaways

- Coverage shows execution, not correctness.
- Good assertions are what turn execution into evidence.
- Missing validation paths often matter more than missing display lines.
- A coverage report is a review aid, not a quality certificate.
