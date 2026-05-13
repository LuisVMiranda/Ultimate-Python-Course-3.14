# Tested Utility Functions Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small module of tested utility functions.
- Run assertion checks through a `--test` flag.
- Keep the default program behavior safe and demonstrative.
- Test normal, boundary, and invalid cases.
- Explain the limits of assertion-based testing before moving to `unittest`.

## 🧠 Layman Explanation

This capstone is a small quality checkpoint. You are not building a testing framework yet. You are proving that you can design a few useful functions, write down their expected behavior, check important boundaries, and keep the program safe to run.

The project uses fictional support-team data because it feels realistic without needing private information, files, networking, accounts, or external services.

> Key mental model: a capstone test set is a compact proof that your rules are intentional.

## 🌍 Why This Matters

Many entry-level bugs come from tiny helpers: bad labels, accepted blank fields, wrong counts, confusing summaries, or unchecked boundaries. A small tested utility module shows that you can protect simple behavior before projects become larger.

| Capstone Feature | Quality Habit |
|---|---|
| Ticket code normalization | predictable formatting |
| Priority labels | controlled allowed values |
| Turnaround calculation | boundary validation |
| Score summary | meaningful aggregation |
| `--test` mode | repeatable verification |

## 📚 Concept Walkthrough

The capstone has three layers:

| Layer | Responsibility | Testing Approach |
|---|---|---|
| Utility functions | normalize, label, calculate, summarize | direct assertions |
| Test helpers | check expected errors | small `assert_raises()` helper |
| Program entry point | choose demo or tests | `argparse` flag |

This is intentionally simpler than a full package. Month 02 will move from beginner assertions to `unittest.TestCase`, richer assertion methods, and formal test discovery.

## 💻 Code Example: Tested Support Utilities

Save this as `support_utilities.py`.

```python
from __future__ import annotations

import argparse


ALLOWED_PRIORITIES = {"Low", "Normal", "High"}


def normalize_ticket_code(raw_code: str) -> str:
    cleaned = raw_code.strip().upper().replace(" ", "-")
    if not cleaned:
        raise ValueError("ticket code is required")
    if len(cleaned) > 16:
        raise ValueError("ticket code must be 16 characters or fewer")
    return cleaned


def priority_label(priority: str) -> str:
    cleaned = priority.strip().title()
    if cleaned not in ALLOWED_PRIORITIES:
        raise ValueError("priority must be Low, Normal, or High")
    return f"Priority: {cleaned}"


def turnaround_days(opened_day: int, closed_day: int) -> int:
    if opened_day < 1 or closed_day < 1:
        raise ValueError("days must be positive")
    if closed_day < opened_day:
        raise ValueError("closed day cannot be before opened day")
    return closed_day - opened_day


def average_score(scores: list[int]) -> float:
    if not scores:
        raise ValueError("at least one score is required")
    for score in scores:
        if not 1 <= score <= 5:
            raise ValueError("scores must be between 1 and 5")
    return round(sum(scores) / len(scores), 2)


def ticket_summary(raw_code: str, priority: str, opened_day: int, closed_day: int, scores: list[int]) -> str:
    code = normalize_ticket_code(raw_code)
    label = priority_label(priority)
    days = turnaround_days(opened_day, closed_day)
    score = average_score(scores)
    return f"{code} | {label} | {days} day(s) | average score {score}"


def assert_raises(expected_error: type[Exception], function, *args) -> None:
    try:
        function(*args)
    except expected_error:
        return
    except Exception as error:
        raise AssertionError(f"expected {expected_error.__name__}, got {type(error).__name__}") from error
    raise AssertionError(f"expected {expected_error.__name__}, but no error was raised")


def run_tests() -> None:
    assert normalize_ticket_code(" ab 123 ") == "AB-123"
    assert priority_label("high") == "Priority: High"
    assert turnaround_days(3, 3) == 0
    assert turnaround_days(3, 8) == 5
    assert average_score([5, 4, 4]) == 4.33
    assert ticket_summary("desk 7", "normal", 2, 5, [3, 4]) == (
        "DESK-7 | Priority: Normal | 3 day(s) | average score 3.5"
    )

    assert_raises(ValueError, normalize_ticket_code, "   ")
    assert_raises(ValueError, priority_label, "urgent")
    assert_raises(ValueError, turnaround_days, 7, 2)
    assert_raises(ValueError, average_score, [])
    assert_raises(ValueError, average_score, [4, 6])


def run_demo() -> None:
    print(ticket_summary("demo 42", "high", 4, 9, [5, 5, 4]))


def main() -> None:
    parser = argparse.ArgumentParser(description="Demonstrate tested support utility functions.")
    parser.add_argument("--test", action="store_true", help="run assertion checks")
    args = parser.parse_args()

    if args.test:
        run_tests()
        print("All support utility checks passed.")
        return

    run_demo()


if __name__ == "__main__":
    main()
```

Run the demo first. Then run the test mode. The program uses no files, network access, shell commands, real customer data, or hidden environment settings.

## ⚠️ Common Mistakes

- Treating this capstone as proof that the program is production-ready.
- Adding many features before testing the small rules.
- Hiding invalid data by guessing a default priority.
- Printing test results without failing when a rule breaks.
- Forgetting to test blank, invalid, and reversed values.

## 💡 Reminder

Small tested utilities are not glamorous, but they are the foundation of reliable larger systems.

## 🧼 Clean-Code Lens

- Keep constants such as allowed priorities visible.
- Keep every utility focused on one rule.
- Use explicit exceptions for invalid runtime data.
- Keep demo mode separate from test mode.
- Avoid private or real-world data in examples.

## 🧪 Practice Tasks

1. Add a `status_label(status)` helper with three allowed statuses.
2. Add normal and invalid checks for the new helper.
3. Add one boundary test to `normalize_ticket_code()`.
4. Change one validation message so it is clearer but still privacy-safe.
5. Write a short capstone review note listing what the checks do not prove yet.

## ✅ Knowledge Check

1. Why does the capstone keep demo mode and test mode separate?
2. Which function checks invalid exception behavior?
3. Why should the program reject an unknown priority instead of guessing?
4. What does this assertion-based capstone not prove yet?
5. How does this month prepare for `unittest`?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: focused helper, allowed values, normal checks, invalid checks
  REVIEW: boundary, message clarity, remaining limits
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: safe demo, assert_raises, data integrity, limited framework, TestCase next
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: the assert statement](https://docs.python.org/3.14/reference/simple_stmts.html#the-assert-statement)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- The capstone turns beginner test thinking into a runnable habit.
- Assertions can protect small expectations while learning.
- Explicit validation is still required for runtime data.
- The next step is formalizing these checks with `unittest`.
