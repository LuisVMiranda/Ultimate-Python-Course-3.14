# Maintaining A Healthy Test Suite

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Recognize signs that a test suite is becoming unhealthy.
- Prioritize flaky, slow, duplicated, and low-value tests.
- Decide when to repair, quarantine, rewrite, or remove a test.
- Keep test maintenance tied to risk instead of annoyance.

## 🧠 Layman Explanation

A test suite is like a smoke alarm system. If alarms ring randomly, people stop trusting them. If batteries die, the system looks present but does not protect anyone. If alarms are only installed in closets, the important rooms are exposed.

Healthy tests are trusted, useful, and maintained.

> Key mental model: a test suite is a product the team uses every day.

## 🌍 Why This Matters

Teams often begin with useful tests and slowly collect problems: flaky checks, unclear names, slow setup, duplicated assertions, tests that know too much about implementation, and skipped tests nobody remembers.

Professional quality includes test maintenance. A green suite that nobody trusts is not a real safety net. A red suite that fails for random reasons slows everyone down and hides real regressions.

## 📚 Concept Walkthrough

| Test Smell | Meaning | Good Response |
|---|---|---|
| Flaky | Passes and fails without a code change | Investigate isolation, timing, randomness |
| Slow | Makes feedback painful | Split, simplify, or move to scheduled runs |
| Duplicated | Repeats same confidence many times | Merge cases or parameterize |
| Brittle | Breaks on harmless refactors | Test behavior instead of internals |
| Stale skip | Disabled with no owner or reason | Review, fix, or remove |

Removing a test is not always careless. Keeping a misleading test can be worse than deleting it, especially when the behavior is no longer required.

## 💻 Code Example

This example ranks test-maintenance issues by risk and action.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TestIssue:
    test_name: str
    failure_rate: float
    average_seconds: float
    protects_critical_behavior: bool
    has_owner: bool


def recommend_action(issue: TestIssue) -> str:
    if issue.failure_rate < 0 or issue.failure_rate > 1:
        raise ValueError("failure_rate must be between 0 and 1")
    if issue.average_seconds < 0:
        raise ValueError("average_seconds cannot be negative")

    if issue.failure_rate > 0.05 and issue.protects_critical_behavior:
        return "repair immediately"
    if issue.failure_rate > 0.05:
        return "quarantine with owner and deadline"
    if issue.average_seconds > 20 and not issue.protects_critical_behavior:
        return "move out of default feedback loop"
    if not issue.has_owner:
        return "assign owner or remove if obsolete"
    return "keep monitoring"


def maintenance_board(issues: list[TestIssue]) -> list[str]:
    return [f"{issue.test_name}: {recommend_action(issue)}" for issue in issues]


def demo() -> None:
    issues = [
        TestIssue("test_payment_total_rounding", 0.08, 0.2, True, True),
        TestIssue("test_export_visual_snapshot", 0.12, 32.0, False, False),
        TestIssue("test_title_normalization", 0.0, 0.1, False, True),
    ]
    for line in maintenance_board(issues):
        print(line)


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

- Ignoring flaky tests until every failure looks suspicious.
- Deleting hard tests just because they are inconvenient.
- Keeping skipped tests forever with no reason or owner.
- Making every slow test run on every small edit.
- Measuring only test count instead of useful confidence.

## 💡 Reminder

Trust is a feature of the test suite. Protect it deliberately.

## 🧼 Clean-Code Lens

- Give skipped or quarantined tests an owner and review date.
- Fix critical flaky tests before adding more lower-value tests.
- Keep slow tests separate when fast feedback matters.
- Remove tests that protect obsolete requirements.
- Prefer behavior-focused assertions over private implementation details.

## 🧪 Practice Tasks

1. Add a `last_reviewed_days_ago` field and recommend review for old issues.
2. Change the slow-test threshold from 20 seconds to 10 seconds.
3. Add an issue for a flaky login test and choose a response.
4. Write a policy sentence for quarantined tests.
5. Explain when deleting a test is responsible.

## ✅ Knowledge Check

1. What is a flaky test?
2. Why are critical flaky tests more urgent than low-risk flaky tests?
3. What is a stale skipped test?
4. Why can too many slow tests hurt team quality?
5. What does it mean to test behavior instead of internals?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: inconsistent result, no code change
END

CHECK 2
BEGIN
  KEYWORDS: user impact, hidden regression, trust
END

CHECK 3
BEGIN
  KEYWORDS: disabled, no owner, no reason, forgotten
END

CHECK 4
BEGIN
  KEYWORDS: feedback delay, context switching, ignored checks
END

CHECK 5
BEGIN
  KEYWORDS: observable outcome, not private implementation
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest skipping tests](https://docs.python.org/3.14/library/unittest.html#skipping-tests-and-expected-failures)
- [Official Python 3.14 documentation: unittest command-line options](https://docs.python.org/3.14/library/unittest.html#command-line-options)
- [Official pytest documentation: skipping test functions](https://docs.pytest.org/en/stable/how-to/skipping.html)
- [Official pytest documentation: how to invoke pytest](https://docs.pytest.org/en/stable/how-to/usage.html)

## 🧭 Takeaways

- Test maintenance is part of quality engineering.
- Flaky tests reduce trust and hide real failures.
- Slow tests should earn their place in the default loop.
- Responsible deletion can improve the signal of the suite.
