# Small Fixtures And Independent Tests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a test fixture is in `unittest`.
- Use `setUp()` for small repeated test data.
- Keep tests independent from each other.
- Avoid shared mutable state that makes tests flaky.
- Decide when explicit local setup is clearer than a fixture.

## 🧠 Layman Explanation

A fixture is the test's workbench. Before you repair a phone, you put the right tools and parts on the table. Before a test runs, you may need a small object, a list of records, or a fake input value.

The danger is leaving a messy workbench for the next test. Each test should start clean.

> Key mental model: fixtures prepare the scene; they should not make tests depend on each other.

## 🌍 Why This Matters

Flaky tests often come from shared state. One test changes a list, another test sees the changed list, and the suite passes or fails depending on order. In a real codebase, that wastes time and erodes trust.

| Fixture Habit | Professional Benefit |
|---|---|
| Fresh objects per test | Reduces hidden coupling |
| Small fictional records | Avoids privacy problems |
| Explicit setup | Makes intent readable |
| No order dependence | Supports discovery and parallel tools later |

## 📚 Concept Walkthrough

`setUp()` runs before each test method on a `TestCase` instance. Use it for repeated setup that is truly shared by many tests.

| Setup Style | Use When |
|---|---|
| Inline arrangement | Only one test needs the data. |
| `setUp()` | Several tests need the same fresh baseline. |
| Helper method | Tests need similar data with small variations. |
| Shared global list | Avoid for mutable test data. |

Even though this realm will later cover larger fixtures and pytest-style concepts, beginner `unittest` suites should first learn fresh, boring setup.

## 💻 Code Example: Fresh Fixtures Per Test

```python
from __future__ import annotations

from dataclasses import dataclass
import unittest


@dataclass
class Ticket:
    code: str
    status: str


class TicketQueue:
    def __init__(self, tickets: list[Ticket]) -> None:
        self._tickets = list(tickets)

    def count_by_status(self, status: str) -> int:
        cleaned_status = status.strip().title()
        return sum(1 for ticket in self._tickets if ticket.status == cleaned_status)

    def close_ticket(self, code: str) -> None:
        for ticket in self._tickets:
            if ticket.code == code:
                ticket.status = "Closed"
                return
        raise ValueError("ticket code was not found")


class TicketQueueTests(unittest.TestCase):
    def setUp(self) -> None:
        self.queue = TicketQueue(
            [
                Ticket("TICKET-0001", "Open"),
                Ticket("TICKET-0002", "Waiting"),
                Ticket("TICKET-0003", "Open"),
            ]
        )

    def test_counts_open_tickets(self) -> None:
        self.assertEqual(self.queue.count_by_status("open"), 2)

    def test_closes_one_ticket_without_affecting_other_tests(self) -> None:
        self.queue.close_ticket("TICKET-0001")

        self.assertEqual(self.queue.count_by_status("Open"), 1)
        self.assertEqual(self.queue.count_by_status("Closed"), 1)

    def test_unknown_ticket_code_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.queue.close_ticket("TICKET-9999")


if __name__ == "__main__":
    unittest.main()
```

Each test gets a new `TicketQueue`. The second test mutates its own queue, but that mutation does not leak into the others.

## ⚠️ Common Mistakes

- Using one global mutable list for the whole test file.
- Putting complex business logic inside `setUp()`.
- Assuming tests run in the order they appear in the file.
- Making fixtures so large that the reader cannot see the scenario.
- Using real customer records as convenient fixture data.

## 💡 Reminder

A fixture should make a test easier to read, not hide the reason the test passes.

## 🧼 Clean-Code Lens

- Keep fixture data small and fictional.
- Build fresh mutable objects for each test.
- Prefer helper methods for scenario variations.
- Keep mutation inside the test that needs it.
- Avoid sleep, clock, network, and file dependencies unless the lesson is explicitly about those boundaries.

## 🧪 Practice Tasks

1. Add a test for counting `"Waiting"` tickets.
2. Add a helper method that creates a queue with one custom ticket.
3. Add a test that closes `"TICKET-0002"`.
4. Explain why `setUp()` is safer than a shared global queue here.
5. Write a short note describing what fixture data would be unsafe to use.

## ✅ Knowledge Check

1. What is a test fixture?
2. When does `setUp()` run?
3. Why can shared mutable state make tests flaky?
4. When is inline setup clearer than `setUp()`?
5. Why should fixture records be fictional?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: waiting count, helper method, close waiting ticket
  EXPLAIN: fresh setup, privacy-safe fixtures
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: preparation, before each test, mutation leak, readability, privacy
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: organizing unittest code](https://docs.python.org/3.14/library/unittest.html#organizing-test-code)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: copy](https://docs.python.org/3.14/library/copy.html)

## 🧭 Takeaways

- Fixtures prepare repeatable test scenarios.
- `setUp()` gives each test a fresh baseline.
- Independent tests are easier to trust and debug.
- Small fictional fixtures protect privacy and clarity.
