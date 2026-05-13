# From Plain Asserts To Unittest TestCase

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what `unittest` adds beyond plain `assert` checks.
- Write a small `unittest.TestCase` class.
- Run test methods through `unittest.main()`.
- Distinguish a test failure from an unexpected error.
- Keep production functions separate from test code.

## 🧠 Layman Explanation

Plain `assert` checks are like sticky notes on your desk: useful, quick, and easy to write. `unittest` is like a checklist system that keeps those notes organized, runs them consistently, and tells the whole team exactly what passed or failed.

You still write expectations. The difference is that `unittest` gives those expectations a standard shape.

> Key mental model: `unittest` turns scattered expectations into named, repeatable test cases.

## 🌍 Why This Matters

In a real job, a test should do more than stop the program. It should explain which behavior broke, keep running other tests, and produce a report that another developer can understand. That is why Python ships `unittest` in the standard library.

| Plain `assert` Script | `unittest` Test Case |
|---|---|
| Stops at the first uncaught failure | Reports each test method |
| Often mixed with demo code | Encourages organized tests |
| Uses general `AssertionError` | Uses specialized assertion methods |
| Fine for learning checks | Better for suites and teams |

## 📚 Concept Walkthrough

`unittest` uses a few core ideas:

| Term | Plain Meaning | Practical Use |
|---|---|---|
| Test case | One scenario to check | "A valid ticket code is accepted." |
| `TestCase` class | A container for related scenarios | Group tests for ticket validation. |
| Test method | A method whose name starts with `test` | Discovered and run by the framework. |
| Assertion method | A clear check such as `assertEqual` | Gives better failure reports. |

The Python documentation describes `TestCase` as the base class for new test cases, and test method names that start with `test` tell the runner what to execute.

## 💻 Code Example: Your First TestCase

Save this as `test_ticket_labels.py` and run it with `python test_ticket_labels.py`.

```python
from __future__ import annotations

import unittest


def format_ticket_label(ticket_id: int, priority: str) -> str:
    if ticket_id < 1:
        raise ValueError("ticket id must be positive")
    cleaned_priority = priority.strip().title()
    if cleaned_priority not in {"Low", "Normal", "High"}:
        raise ValueError("priority must be Low, Normal, or High")
    return f"TICKET-{ticket_id:04d} | {cleaned_priority}"


class TicketLabelTests(unittest.TestCase):
    def test_formats_valid_ticket_label(self) -> None:
        self.assertEqual(format_ticket_label(42, " high "), "TICKET-0042 | High")

    def test_rejects_zero_ticket_id(self) -> None:
        with self.assertRaises(ValueError):
            format_ticket_label(0, "Normal")

    def test_rejects_unknown_priority(self) -> None:
        with self.assertRaises(ValueError):
            format_ticket_label(7, "Emergency")


if __name__ == "__main__":
    unittest.main()
```

The production function does the work. The test class checks behavior. The `if __name__ == "__main__"` block lets the file run directly.

## ⚠️ Common Mistakes

- Naming methods `check_something` instead of starting with `test`.
- Testing printed text when a return value would be easier to verify.
- Writing one giant test method for many unrelated rules.
- Catching exceptions manually instead of using `assertRaises`.
- Treating tests as a place to hide business rules that should live in production code.

## 💡 Reminder

A useful `unittest` method has a name that explains the behavior being protected.

## 🧼 Clean-Code Lens

- Keep test method names specific.
- Keep production code importable and separate from the runner.
- Use `self.assertEqual()` instead of bare `assert` inside `TestCase`.
- Test public behavior, not every temporary variable.
- Use fictional data when examples look like workplace records.

## 🧪 Practice Tasks

1. Add a test for the lowest valid ticket id.
2. Add a test that `"low"` becomes `"Low"`.
3. Rename one test method to make its protected behavior clearer.
4. Add a `format_ticket_label(9999, "Normal")` case.
5. Write a short note explaining which behavior each test protects.

## ✅ Knowledge Check

1. Why does a `unittest` test method usually start with `test`?
2. What does `unittest.TestCase` provide?
3. Why is `assertRaises` clearer than a manual `try` block for this beginner case?
4. What is the difference between a failure and an unexpected error?
5. Why should the production function stay outside the test class?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: boundary case, normalization case, clearer method name
  REVIEW: one behavior per test, fictional data only
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: discovery naming, TestCase assertions, expected exception, failure vs error, separation
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: the assert statement](https://docs.python.org/3.14/reference/simple_stmts.html#the-assert-statement)
- [Python Testing Tools Taxonomy](https://wiki.python.org/moin/PythonTestingToolsTaxonomy)

## 🧭 Takeaways

- `unittest` gives beginner checks a standard team-friendly structure.
- Test methods should be small, named, and focused.
- `TestCase` assertion methods make reports clearer than scattered plain `assert` statements.
- The next step is learning which assertion method communicates each expectation best.
