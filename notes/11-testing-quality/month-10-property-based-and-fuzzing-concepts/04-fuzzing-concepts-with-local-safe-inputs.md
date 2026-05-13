# Fuzzing Concepts With Local Safe Inputs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain fuzzing as robustness testing with generated inputs.
- Keep fuzz-style checks local, legal, and defensive.
- Test a parser without calling external systems.
- Distinguish expected validation errors from crashes.

## 🧠 Layman Explanation

Fuzzing is like handing your program many weird forms and checking whether it stays polite. Some forms are valid. Some are nonsense. The program should either accept valid data or reject invalid data clearly. It should not crash, hang, leak private details, or start touching systems it was never supposed to touch.

In this course, fuzzing concepts stay local and defensive. We generate fictional strings and feed them to our own parser.

> Key mental model: fuzzing asks, "Can this code handle strange input safely?"

## 🌍 Why This Matters

Real applications receive surprising input from users, files, APIs, queues, logs, and old systems. Robust code needs planned behavior for invalid input.

Safe fuzz-style checks can reveal:

- Unhandled exceptions.
- Parser assumptions.
- Missing length limits.
- Unicode and whitespace issues.
- Error messages that expose too much detail.

This lesson does not test live targets, scan networks, attack services, or use real private data. It teaches the local testing pattern behind robustness work.

## 📚 Concept Walkthrough

| Concept | Meaning | Safe Beginner Boundary |
|---|---|---|
| Fuzz input | Generated unusual data | Fictional strings only |
| Parser | Code that converts text to structure | Local function under your control |
| Expected rejection | Clear validation error | No traceback or private path |
| Crash | Unplanned exception | Test should catch and report |
| Budget | Limit on generated work | Keep tests fast and repeatable |

Fuzzing is not permission to aim tools at other people's systems. Treat it as a defensive engineering technique for code you own or have explicit permission to test.

## 💻 Code Example

This local parser accepts strings such as `high: password reset`. Generated tests verify that any string either parses into safe fields or raises a clear `ValueError`.

```python
from __future__ import annotations

from dataclasses import dataclass

from hypothesis import given, strategies as st


ALLOWED_PRIORITIES = {"low", "normal", "high", "urgent"}


@dataclass(frozen=True)
class ParsedTicket:
    priority: str
    title: str


def parse_ticket_line(line: str) -> ParsedTicket:
    if len(line) > 120:
        raise ValueError("ticket line is too long")
    if ":" not in line:
        raise ValueError("ticket line must contain ':'")

    raw_priority, raw_title = line.split(":", maxsplit=1)
    priority = raw_priority.strip().lower()
    title = " ".join(raw_title.split())

    if priority not in ALLOWED_PRIORITIES:
        raise ValueError("unknown priority")
    if not title:
        raise ValueError("ticket title is required")

    return ParsedTicket(priority=priority, title=title)


@given(st.text(max_size=160))
def test_ticket_parser_accepts_or_rejects_cleanly(line: str) -> None:
    try:
        parsed = parse_ticket_line(line)
    except ValueError as error:
        assert str(error) in {
            "ticket line is too long",
            "ticket line must contain ':'",
            "unknown priority",
            "ticket title is required",
        }
    else:
        assert parsed.priority in ALLOWED_PRIORITIES
        assert parsed.title
        assert parsed.title == parsed.title.strip()
        assert len(parsed.title) <= 120
```

The property does not claim every string is valid. It claims the parser handles every generated string in a planned way.

## ⚠️ Common Mistakes

- Running fuzzing tools against live services without authorization.
- Treating every invalid input as a test failure.
- Letting generated tests run without a size or time budget.
- Returning raw exception details to users.
- Forgetting to preserve a discovered crash as a regression test.

## 💡 Reminder

For beginner course work, fuzz locally against your own functions with fictional data and clear limits.

## 🧼 Clean-Code Lens

- Validate length before deeper parsing.
- Raise specific, public-safe errors.
- Keep parser logic separate from file, network, and shell operations.
- Test both valid parsed output and planned rejection.
- Keep generated input sizes bounded.

## 🧪 Practice Tasks

1. Add a valid example test for `"urgent: login locked"`.
2. Add a rejection test for a line longer than 120 characters.
3. Add a new allowed priority and update the parser and tests.
4. Explain why `"unknown priority"` is safer than a raw traceback.
5. Write a property for a comma-separated tag parser.

## ✅ Knowledge Check

1. What does fuzzing try to learn about input-handling code?
2. Why is a `ValueError` sometimes the correct result?
3. Why should fuzz-style beginner tests avoid live systems?
4. What does the code example check after successful parsing?
5. Why are input length limits useful in robustness tests?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: strange input, robustness, planned behavior
END

CHECK 2
BEGIN
  KEYWORDS: invalid data, clear rejection, expected failure
END

CHECK 3
BEGIN
  KEYWORDS: authorization, safety, legal boundary, no targets
END

CHECK 4
BEGIN
  KEYWORDS: allowed priority, nonempty title, stripped title
END

CHECK 5
BEGIN
  KEYWORDS: resource control, clear errors, avoid huge cases
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [Hypothesis official documentation: quickstart](https://hypothesis.readthedocs.io/en/latest/quickstart.html)
- [Hypothesis official documentation: strategies](https://hypothesis.readthedocs.io/en/latest/reference/strategies.html)

## 🧭 Takeaways

- Fuzzing concepts are about robust handling of unusual input.
- Invalid input should produce planned rejection, not unplanned crashes.
- Safe course examples stay local, fictional, bounded, and defensive.
- Parser tests should verify both success contracts and public-safe errors.
