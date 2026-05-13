# 02 - `unittest` Assertions and Test Structure

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Structure tests with arrange, act, and assert.
- Choose specific `unittest` assertions instead of vague checks.
- Use Python 3.14 assertion helpers for strings, attributes, and subclasses.
- Test exceptions, logs, and table-like input cases.
- Keep test files readable as a project grows.

## 🧠 Layman Explanation

A test is a small inspection checklist. The checklist should say exactly what you are inspecting.

If you write "something should be okay," the checklist is weak. If you write "the report starts with the customer name and ends with the total," the checklist is useful.

`unittest` gives you many assertion methods so your tests can be precise.

> Mental model: choose the assertion that describes the promise, not just one that happens to pass.

## 🌍 Why This Matters

Professional test failures should help a developer move quickly from "something failed" to "this behavior broke." Specific assertions produce better failure messages and make tests easier to review.

Python 3.14 adds useful `unittest` assertions such as:

- `assertStartsWith()` and `assertEndsWith()` for string or byte prefixes and suffixes.
- `assertHasAttr()` and `assertNotHasAttr()` for object capability checks.
- `assertIsSubclass()` and `assertNotIsSubclass()` for class relationships.

Older assertions still matter. `assertEqual()`, `assertIn()`, `assertRaises()`, and `assertLogs()` remain everyday tools.

## 📚 Concept Walkthrough

| Assertion | Checks | Use When |
|---|---|---|
| `assertEqual(a, b)` | Values are equal | Exact result matters |
| `assertIn(item, container)` | Membership | A report includes a label |
| `assertRaises(Error)` | Exception happens | Invalid input is rejected |
| `assertStartsWith(text, prefix)` | Text prefix | Output has required heading |
| `assertEndsWith(text, suffix)` | Text suffix | File name or report footer matters |
| `assertHasAttr(obj, name)` | Attribute exists | Object follows expected shape |
| `assertLogs(logger, level)` | Log message emitted | Important event is observable |

## 💻 Code Example

This example tests a report formatter for a small operations dashboard.

```python
import logging
import unittest


LOGGER = logging.getLogger("course.reports")


def format_status_report(service_name: str, status: str, incidents: int) -> str:
    cleaned_service_name = service_name.strip()
    cleaned_status = status.strip().upper()

    if not cleaned_service_name:
        raise ValueError("service_name is required")
    if cleaned_status not in {"OK", "WARN", "ERROR"}:
        raise ValueError(f"Unknown status: {status}")
    if incidents < 0:
        raise ValueError("incidents must not be negative")

    LOGGER.info("formatted status report for %s", cleaned_service_name)
    return f"{cleaned_service_name}: {cleaned_status} ({incidents} incidents)"


class FormatStatusReportTests(unittest.TestCase):
    def test_report_contains_service_and_status(self) -> None:
        report = format_status_report("Billing API", "warn", 2)

        self.assertStartsWith(report, "Billing API:")
        self.assertIn("WARN", report)
        self.assertEndsWith(report, "(2 incidents)")

    def test_blank_service_name_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            format_status_report("   ", "OK", 0)

    def test_formatting_is_logged(self) -> None:
        with self.assertLogs("course.reports", level="INFO") as captured:
            format_status_report("Search", "OK", 0)

        self.assertEqual(
            captured.output,
            ["INFO:course.reports:formatted status report for Search"],
        )


if __name__ == "__main__":
    unittest.main()
```

The tests make separate promises: report shape, invalid input, and observability through logging.

## 🧱 Arrange, Act, Assert

| Phase | Question | Example |
|---|---|---|
| Arrange | What situation are you setting up? | `service_name = "Search"` |
| Act | What behavior are you running? | `report = format_status_report(...)` |
| Assert | What should be true after? | `self.assertIn("OK", report)` |

Keep these phases visually simple. Blank lines between them often make tests easier to read.

## 🧪 Testing Several Similar Cases

Subtests let one test cover a small table of related examples while still reporting which case failed.

```python
class StatusValidationTests(unittest.TestCase):
    def test_supported_statuses_are_accepted(self) -> None:
        valid_statuses = ["OK", "warn", " error "]

        for status in valid_statuses:
            with self.subTest(status=status):
                report = format_status_report("Payments", status, 0)

                self.assertIn(status.strip().upper(), report)
```

Use subtests for clear variations, not to hide an entire application inside one giant test.

## 🧩 Testing Object Shape

When you start using objects and protocols, shape checks can be useful in focused places.

```python
class FileReporter:
    extension = ".txt"

    def build_name(self, base_name: str) -> str:
        return f"{base_name}{self.extension}"


class FileReporterTests(unittest.TestCase):
    def test_reporter_exposes_expected_methods(self) -> None:
        reporter = FileReporter()

        self.assertHasAttr(reporter, "build_name")
        self.assertHasAttr(reporter, "extension")
```

Do not use shape checks as a substitute for behavior tests. They are a supplement.

## ⚠️ Common Mistakes

- Using `assertTrue(result == expected)` instead of `assertEqual(result, expected)`.
- Combining many unrelated behaviors into one test.
- Naming tests after implementation details instead of expected behavior.
- Testing logs by reading the console instead of using `assertLogs()`.
- Making test data so abstract that the reader cannot see the business rule.
- Using Python 3.14-only assertions without remembering the project baseline.

## 💡 Reminder

A failing test should explain the broken promise as directly as possible.

## 🧼 Clean-Code Lens

- Start test names with `test_`.
- Name the expected behavior in the test method.
- Use specific assertions for better failure messages.
- Keep setup data short and meaningful.
- Use subtests for small tables of related cases.
- Avoid real files unless the file boundary is the thing being tested.

## 🧪 Practice Tasks

1. Write tests for a `build_invoice_filename(customer_id: str) -> str` function that returns names ending in `.txt`.
2. Use `assertStartsWith()` to verify the filename begins with the cleaned customer ID.
3. Use `assertEndsWith()` to verify the extension.
4. Add an invalid-input test for a blank customer ID.
5. Add one `subTest()` loop for three valid customer IDs.

## ✅ Knowledge Check

1. Why is `assertEqual()` usually clearer than `assertTrue(a == b)`?
2. When should you use `assertRaises()`?
3. What is the benefit of `subTest()`?
4. Why should log behavior be tested with `assertLogs()` instead of console inspection?
5. Which Python 3.14 assertion helps check that an object exposes an expected attribute?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: customer ID, cleaned text, filename result
END

TASK 2
BEGIN
  CONSIDER: assertStartsWith, expected prefix
END

TASK 3
BEGIN
  CONSIDER: assertEndsWith, .txt suffix
END

TASK 4
BEGIN
  CONSIDER: blank string, ValueError, assertRaises
END

TASK 5
BEGIN
  CONSIDER: for loop, subTest, readable cases
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: failure message, rejected input, case isolation, logger capture, assertHasAttr
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [What’s New in Python 3.14: `unittest`](https://docs.python.org/3.14/whatsnew/3.14.html#unittest)
- [Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)

## 🧭 Takeaways

- Test structure should be easy to scan.
- Specific assertions produce better failure messages.
- Python 3.14 adds useful assertion helpers for common checks.
- `assertLogs()` tests observability without reading the terminal.
- Good tests are small, named, and behavior-focused.

