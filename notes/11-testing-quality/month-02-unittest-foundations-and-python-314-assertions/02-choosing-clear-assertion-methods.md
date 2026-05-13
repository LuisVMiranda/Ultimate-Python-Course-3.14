# Choosing Clear Assertion Methods

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose assertion methods that match the behavior being tested.
- Use equality, truth, membership, string, and attribute assertions.
- Explain why Python 3.14 added more specialized `TestCase` assertions.
- Avoid vague tests that hide the real rule.
- Write failure messages only when they add useful context.

## 🧠 Layman Explanation

An assertion method is the test's measuring tool. You would not use a ruler to weigh flour. In the same way, you should not use one generic assertion for every kind of check.

`self.assertEqual()` is good when two values should match. `self.assertIn()` is good when one value should appear inside a collection. Python 3.14 adds methods such as `assertStartsWith()`, `assertEndsWith()`, and `assertHasAttr()` so your test can say exactly what it means.

> Key mental model: choose the assertion that names the promise you are checking.

## 🌍 Why This Matters

Good assertion choices save debugging time. When a test fails in a professional codebase, the report should point toward the broken rule, not force the reader to decode a vague boolean expression.

| Promise | Prefer | Avoid |
|---|---|---|
| Two values match | `assertEqual(a, b)` | `assertTrue(a == b)` |
| A value is accepted | `assertIn(value, allowed)` | Long nested boolean expressions |
| A string shape is correct | `assertStartsWith`, `assertEndsWith` | Manual slicing checks |
| An object exposes an API | `assertHasAttr` | Calling an attribute just to see if it crashes |

## 📚 Concept Walkthrough

Python 3.14's `unittest.TestCase` includes new assertion methods for common string and attribute promises. These methods are not magic. They are clearer wrappers around normal Python behavior.

| Assertion | Checks | Real-World Use |
|---|---|---|
| `assertEqual(a, b)` | exact equality | formatted labels, totals, normalized values |
| `assertIn(a, b)` | membership | allowed status values |
| `assertStartsWith(s, prefix)` | string prefix | generated ticket ids |
| `assertEndsWith(s, suffix)` | string suffix | file-like labels or status text |
| `assertHasAttr(obj, name)` | object attribute exists | public result object shape |

Use the most specific assertion your Python version supports. For this course, Python 3.14 is the baseline.

## 💻 Code Example: Specific Assertions For Clear Reports

```python
from __future__ import annotations

from dataclasses import dataclass
import unittest


@dataclass(frozen=True)
class TicketView:
    code: str
    status: str
    owner: str


def build_ticket_view(ticket_id: int, status: str, owner: str) -> TicketView:
    if ticket_id < 1:
        raise ValueError("ticket id must be positive")
    cleaned_status = status.strip().title()
    if cleaned_status not in {"Open", "Waiting", "Closed"}:
        raise ValueError("status must be Open, Waiting, or Closed")
    cleaned_owner = owner.strip()
    if not cleaned_owner:
        raise ValueError("owner is required")
    return TicketView(code=f"TICKET-{ticket_id:04d}", status=cleaned_status, owner=cleaned_owner)


class TicketViewAssertionTests(unittest.TestCase):
    def test_builds_expected_ticket_view(self) -> None:
        view = build_ticket_view(12, " open ", "Avery")

        self.assertEqual(view.status, "Open")
        self.assertIn(view.status, {"Open", "Waiting", "Closed"})
        self.assertStartsWith(view.code, "TICKET-")
        self.assertEndsWith(view.code, "0012")
        self.assertHasAttr(view, "owner")

    def test_rejects_missing_owner(self) -> None:
        with self.assertRaises(ValueError):
            build_ticket_view(12, "Open", "   ")


if __name__ == "__main__":
    unittest.main()
```

This example checks data shape and business rules without touching files, accounts, networks, or private records.

## ⚠️ Common Mistakes

- Using `assertTrue()` for everything.
- Checking a long string with one huge equality assertion when prefix, suffix, and important pieces would be clearer.
- Adding custom failure messages that repeat what the assertion already reports.
- Testing a dataclass's generated behavior instead of your business rule.
- Forgetting that Python 3.14-specific methods require Python 3.14 or newer.

## 💡 Reminder

The best assertion method makes the test readable even before it fails.

## 🧼 Clean-Code Lens

- Prefer exact assertions over broad truthiness checks.
- Use membership checks for controlled vocabularies.
- Keep object-shape checks focused on public attributes.
- Avoid checking private implementation details.
- Keep failure messages short and privacy-safe.

## 🧪 Practice Tasks

1. Add a test that checks a `"Waiting"` status.
2. Add a test that rejects an invalid status.
3. Replace one `assertTrue()` idea with a more specific assertion.
4. Add a `self.assertNotStartsWith()` check for an invalid-looking prefix in a separate safe example.
5. Write one sentence explaining why `assertHasAttr()` is clearer than calling `getattr()` manually in this test.

## ✅ Knowledge Check

1. Why is `assertEqual(a, b)` usually better than `assertTrue(a == b)`?
2. Which Python 3.14 assertion checks a string prefix?
3. When would `assertIn()` be a good choice?
4. Why should tests avoid private implementation details?
5. What risk appears if a team runs this lesson's tests on Python 3.13?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: waiting case, invalid status case, specific assertion
  CONSIDER: Python 3.14 baseline, public API, readable failure
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: clearer report, assertStartsWith, membership, public behavior, version mismatch
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest assert methods](https://docs.python.org/3.14/library/unittest.html#test-cases)
- [Official Python 3.14 What's New: unittest updates](https://docs.python.org/3.14/whatsnew/3.14.html#unittest)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Assertion choice is part of test design.
- Python 3.14 adds clearer string and attribute assertions to `unittest`.
- Specific assertions make failures easier to read.
- Tests should describe public behavior, not temporary implementation choices.
