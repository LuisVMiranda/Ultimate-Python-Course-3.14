# 01 - Testing as a Design Habit

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain testing in everyday language.
- Identify behavior that deserves a test.
- Separate easy-to-test logic from input/output code.
- Write a small `unittest` test for a realistic business rule.
- Connect tests to confidence, refactoring, and job-market expectations.

## 🧠 Layman Explanation

Testing is like checking a receipt before you leave the store. You do not need to understand the cashier's machine. You only need to know whether the items, prices, and total match what should have happened.

In Python, a test is code that checks another piece of code. It gives the program a known situation and verifies the result.

> Mental model: a good test is a small promise written down so future changes cannot silently break it.

## 🌍 Why This Matters

In real work, software keeps changing. A teammate adds a feature. A customer reports an edge case. A manager asks for a new report format. Without tests, every change becomes a nervous manual inspection.

Tests help developers:

- Refactor code without guessing.
- Protect rules that money, privacy, or operations depend on.
- Explain expected behavior to teammates.
- Catch regressions before users find them.
- Build a portfolio project that looks professional instead of improvised.

Testing is not separate from design. Code that is hard to test is often hard to understand, hard to reuse, and hard to maintain.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Behavior | What the code promises to do | `classify_score(82)` returns `"pass"` |
| Test case | One situation you check | Empty input is rejected |
| Assertion | The claim the test verifies | Result equals expected value |
| Edge case | Unusual input that still matters | Score exactly equals the passing threshold |
| Regression | A fixed bug that comes back | Parser accepts a bad date again |
| Testable design | Code shaped so behavior can be checked | Pure functions for rules, separate file I/O |

## 💻 Code Example

Imagine a support team wants to label tickets by urgency. The rule should be easy to test before it is connected to a menu, file, database, or web page.

```python
import unittest


def classify_ticket(priority: str, wait_hours: int) -> str:
    normalized_priority = priority.strip().lower()

    if wait_hours < 0:
        raise ValueError("wait_hours must not be negative")
    if normalized_priority not in {"low", "medium", "high"}:
        raise ValueError(f"Unknown priority: {priority}")
    if normalized_priority == "high" or wait_hours >= 24:
        return "urgent"
    if normalized_priority == "medium" or wait_hours >= 8:
        return "normal"
    return "low"


class ClassifyTicketTests(unittest.TestCase):
    def test_high_priority_ticket_is_urgent(self) -> None:
        result = classify_ticket("high", 1)

        self.assertEqual(result, "urgent")

    def test_old_ticket_becomes_urgent(self) -> None:
        result = classify_ticket("low", 24)

        self.assertEqual(result, "urgent")

    def test_negative_wait_time_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            classify_ticket("low", -1)


if __name__ == "__main__":
    unittest.main()
```

The function does not ask for input or print output. That keeps the rule easy to test.

## 🧱 What Should You Test?

| Code Area | Test It? | Reason |
|---|---:|---|
| Business rules | Yes | They decide important outcomes |
| Formatting functions | Yes | Reports and CLI output need consistency |
| File parsing | Yes | External data is messy |
| Simple one-line wrappers | Maybe | Test through the behavior they support |
| Print-only menu loops | Usually indirectly | Keep real logic outside the loop |
| Third-party library internals | No | Test how your code uses the library |

Start with the behavior that would embarrass or harm the project if it broke.

## 🧪 Testable Design Pattern

Separate the part that decides from the part that talks to the outside world.

```python
def parse_wait_hours(raw_value: str) -> int:
    cleaned = raw_value.strip()
    if not cleaned.isdecimal():
        raise ValueError("Wait hours must be a whole number.")
    return int(cleaned)


def ask_wait_hours() -> int:
    raw_value = input("Wait hours: ")
    return parse_wait_hours(raw_value)
```

`parse_wait_hours()` is easy to test. `ask_wait_hours()` is a small boundary around user input.

## 🔐 Safety And Reliability Lens

Tests are a security and reliability tool when they protect boundaries:

| Boundary | Test Example |
|---|---|
| User input | Blank priority is rejected |
| Files | Missing file produces a clear error |
| Money-like values | Decimal values are rounded by policy |
| Logs | Sensitive message text is not copied into reports |
| Paths | Output cannot overwrite input by accident |
| Network later | Timeout or failed response is handled |

A test cannot prove a program is perfect, but it can make known risks harder to reintroduce.

## ⚠️ Common Mistakes

- Testing only the happy path.
- Testing private helper details before public behavior.
- Mixing input, printing, file access, and calculation in one function.
- Writing tests with vague names such as `test_thing`.
- Trusting coverage numbers without checking what behavior is protected.
- Waiting until the whole project is finished before writing the first test.

## 💡 Reminder

If a rule matters, make it a small function first, then test it.

## 🧼 Clean-Code Lens

- Name tests after the behavior they protect.
- Keep each test focused on one main idea.
- Use small, realistic inputs.
- Test accepted and rejected data.
- Keep external effects at the edge of the program.
- Prefer clear assertions over clever test helpers.

## 🧪 Practice Tasks

1. Write a `calculate_late_fee(days_late: int) -> int` function where the fee is `0` for no delay, `5` for 1-7 days, and `15` after 7 days.
2. Add tests for `0`, `1`, `7`, and `8` days late.
3. Add a test that rejects negative days.
4. Refactor a menu-style input function so the calculation can be tested separately.
5. Write one regression test idea for a bug where `7` days was accidentally charged as `15`.

## ✅ Knowledge Check

1. Why are pure functions easier to test than functions that call `input()`?
2. What is a regression test?
3. Why should tests include rejected input?
4. What behavior does `assertRaises()` protect in the ticket example?
5. Why is testable design also a maintainability habit?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: threshold, 0 days, 1-7 days, more than 7 days
END

TASK 2
BEGIN
  CONSIDER: assertEqual, boundary values, clear test names
END

TASK 3
BEGIN
  CONSIDER: ValueError, assertRaises, invalid input
END

TASK 4
BEGIN
  CONSIDER: parse first, calculate second, input at edge
END

TASK 5
BEGIN
  CONSIDER: exact boundary 7, expected small fee, regression name
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: no side effects, fixed bug, unsafe data, exception behavior, easier refactor
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 Tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Python 3.14 Tutorial: Defining Functions](https://docs.python.org/3.14/tutorial/controlflow.html#defining-functions)

## 🧭 Takeaways

- Tests are written promises about behavior.
- Testable code keeps decisions separate from input/output.
- Edge cases and rejected inputs matter.
- Regression tests keep fixed bugs fixed.
- Testing is a design habit, not only a checking habit.

