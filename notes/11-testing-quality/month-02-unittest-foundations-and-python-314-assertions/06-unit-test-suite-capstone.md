# Unit Test Suite Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small production module and a focused `unittest` suite.
- Use Python 3.14 assertion methods in realistic checks.
- Test valid behavior, invalid input, and object shape.
- Run the program in safe demo mode or test mode.
- Review a beginner unit test suite for maintainability.

## 🧠 Layman Explanation

This capstone is the step from "I checked a function" to "I have a small suite." A suite is a set of related tests that can run together and tell you whether the important rules still hold.

The project uses fictional service-ticket data. It feels like a workplace task, but it does not require private records, files, databases, web requests, accounts, secrets, or shell commands.

> Key mental model: a unit test suite is a repeatable safety net around a small set of promises.

## 🌍 Why This Matters

Entry-level developers often inherit small business rules: normalize a code, classify a ticket, reject impossible values, and show a summary. These rules look simple until a change breaks one of them. A `unittest` suite gives you a professional way to prove the rules still work.

| Capstone Feature | Test Habit |
|---|---|
| Ticket code normalization | Check exact output and string shape |
| Priority normalization | Test controlled vocabulary |
| Service-level classification | Test boundaries |
| Summary object | Test public attributes |
| `--test` mode | Run repeatable verification |

## 📚 Concept Walkthrough

The capstone has two layers:

| Layer | Responsibility | Testing Focus |
|---|---|---|
| Production functions | normalize, classify, summarize | direct unit tests |
| `TestCase` suite | group scenarios | precise assertions and exception tests |

The command-line entry point stays simple: default demo mode prints a fictional summary, while `--test` runs the suite through `unittest`.

## 💻 Code Example: Tested Service Ticket Suite

Save this as `service_ticket_suite.py`. Run `python service_ticket_suite.py` for the demo, and `python service_ticket_suite.py --test` for the test suite.

```python
from __future__ import annotations

import argparse
from dataclasses import dataclass
import sys
import unittest


ALLOWED_PRIORITIES = {"Low", "Normal", "High"}


@dataclass(frozen=True)
class TicketSummary:
    code: str
    priority: str
    wait_days: int
    service_level: str


def normalize_ticket_code(raw_code: str) -> str:
    cleaned = raw_code.strip().upper().replace(" ", "-")
    if not cleaned:
        raise ValueError("ticket code is required")
    if len(cleaned) > 16:
        raise ValueError("ticket code must be 16 characters or fewer")
    if not cleaned.startswith("TICKET-"):
        cleaned = f"TICKET-{cleaned}"
    return cleaned


def normalize_priority(priority: str) -> str:
    cleaned = priority.strip().title()
    if cleaned not in ALLOWED_PRIORITIES:
        raise ValueError("priority must be Low, Normal, or High")
    return cleaned


def classify_service_level(priority: str, wait_days: int) -> str:
    cleaned_priority = normalize_priority(priority)
    if wait_days < 0:
        raise ValueError("wait days cannot be negative")
    if wait_days > 30:
        raise ValueError("wait days is outside the review window")
    if cleaned_priority == "High" and wait_days >= 2:
        return "Needs review"
    if wait_days >= 5:
        return "Needs review"
    return "On track"


def build_ticket_summary(raw_code: str, priority: str, wait_days: int) -> TicketSummary:
    cleaned_priority = normalize_priority(priority)
    return TicketSummary(
        code=normalize_ticket_code(raw_code),
        priority=cleaned_priority,
        wait_days=wait_days,
        service_level=classify_service_level(cleaned_priority, wait_days),
    )


def format_summary(summary: TicketSummary) -> str:
    return f"{summary.code} | {summary.priority} | {summary.wait_days} day(s) | {summary.service_level}"


class ServiceTicketSuiteTests(unittest.TestCase):
    def test_normalizes_ticket_code(self) -> None:
        code = normalize_ticket_code(" 42 ")

        self.assertEqual(code, "TICKET-42")
        self.assertStartsWith(code, "TICKET-")

    def test_keeps_existing_ticket_prefix(self) -> None:
        self.assertEqual(normalize_ticket_code(" ticket-100 "), "TICKET-100")

    def test_rejects_blank_ticket_code(self) -> None:
        with self.assertRaisesRegex(ValueError, "ticket code is required"):
            normalize_ticket_code("   ")

    def test_normalizes_priority(self) -> None:
        self.assertEqual(normalize_priority(" high "), "High")
        self.assertIn(normalize_priority("normal"), ALLOWED_PRIORITIES)

    def test_rejects_unknown_priority(self) -> None:
        with self.assertRaisesRegex(ValueError, "priority must be"):
            normalize_priority("Urgent")

    def test_classifies_service_level_boundaries(self) -> None:
        self.assertEqual(classify_service_level("High", 1), "On track")
        self.assertEqual(classify_service_level("High", 2), "Needs review")
        self.assertEqual(classify_service_level("Normal", 5), "Needs review")

    def test_rejects_invalid_wait_days(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            classify_service_level("Low", -1)
        with self.assertRaisesRegex(ValueError, "outside the review window"):
            classify_service_level("Low", 40)

    def test_builds_summary_object_shape(self) -> None:
        summary = build_ticket_summary("demo 7", "normal", 3)

        self.assertHasAttr(summary, "code")
        self.assertHasAttr(summary, "service_level")
        self.assertEqual(summary.priority, "Normal")
        self.assertEqual(summary.service_level, "On track")

    def test_formats_summary_for_demo_output(self) -> None:
        summary = TicketSummary("TICKET-7", "High", 2, "Needs review")

        self.assertEqual(format_summary(summary), "TICKET-7 | High | 2 day(s) | Needs review")
        self.assertEndsWith(format_summary(summary), "Needs review")


def run_tests() -> int:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ServiceTicketSuiteTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


def run_demo() -> None:
    summary = build_ticket_summary("demo 7", "high", 2)
    print(format_summary(summary))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Demonstrate a small unittest-backed ticket suite.")
    parser.add_argument("--test", action="store_true", help="run the unit test suite")
    args = parser.parse_args(argv)

    if args.test:
        return run_tests()

    run_demo()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
```

The test suite checks the public rules. It does not inspect private internals, depend on test order, call external services, or use real customer data.

## ⚠️ Common Mistakes

- Letting the demo mode mutate files or depend on local machine state.
- Adding tests for every line instead of every important behavior.
- Forgetting invalid cases because valid cases are easier to write.
- Using Python 3.14-only assertions while accidentally running an older Python.
- Treating the capstone suite as proof of all product quality.

## 💡 Reminder

A small suite is valuable when it protects the rules most likely to break.

## 🧼 Clean-Code Lens

- Keep validation in production functions.
- Keep the command-line entry point thin.
- Use specific assertion methods for clearer reports.
- Use fictional data and privacy-safe messages.
- Keep tests deterministic and independent.

## 🧪 Practice Tasks

1. Add a test for a 16-character ticket code boundary.
2. Add a valid `"Low"` priority service-level case.
3. Add one test for a too-long ticket code.
4. Add a `--verbose-demo` flag idea in notes only, without implementing it yet.
5. Write a capstone review listing three behaviors the suite protects and two it does not.

## ✅ Knowledge Check

1. Why does the capstone use `unittest.defaultTestLoader` in `run_tests()`?
2. Which assertions in the capstone are Python 3.14-specific?
3. Why is `main()` written to accept `argv`?
4. What invalid boundaries does the suite test?
5. Why is this still a unit test suite rather than a full system test?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: boundary, low priority case, too-long rejection
  REVIEW: protected rules, untested product concerns, no full solution copy
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: load TestCase suite, assertStartsWith/assertEndsWith/assertHasAttr, testable main, invalid code/wait/priority, unit boundary
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 What's New: unittest assertion additions](https://docs.python.org/3.14/whatsnew/3.14.html#unittest)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)

## 🧭 Takeaways

- A `unittest` suite groups related behavior into repeatable checks.
- Python 3.14's specialized assertions can make test intent clearer.
- Safe demo mode and test mode should stay separate.
- Passing unit tests are strong evidence for small rules, not a substitute for every kind of quality review.
