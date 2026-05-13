# Debug Logging And Breakpoints Safely

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use debug logs to understand behavior without changing results.
- Decide when a breakpoint is useful.
- Avoid leaking secrets or private data while debugging.
- Keep temporary debugging tools out of permanent production paths unless intentional.

## 🧠 Layman Explanation

Debug logging is like leaving sticky notes along a process: "I entered this step," "I chose this branch," "I rejected this input." A breakpoint is like pressing pause so you can inspect the room.

Both tools are helpful. Both can become dangerous if they reveal private data or stay in the wrong place.

> Key mental model: debugging tools should illuminate behavior, not expose people.

## 🌍 Why This Matters

Teams debug with local logs, CI output, development consoles, and sometimes production observability tools. A careless `print(customer)` or raw exception message can expose private data. A forgotten `breakpoint()` can freeze automation.

Professional debugging balances visibility with safety.

## 📚 Concept Walkthrough

| Tool | Good Use | Risk |
|---|---|---|
| `logging.debug()` | Show branch decisions during local diagnosis | May expose raw data if messages are careless. |
| `print()` | Quick local experiment | Easy to forget and noisy in tests. |
| `breakpoint()` / `pdb` | Pause interactive local execution | Bad for CI or noninteractive scripts. |
| Redaction helper | Preserve useful shape without private values | Must be applied consistently. |
| Test capture | Assert logs stay safe | Prevents accidental leaks. |

The goal is not to ban debugging tools. The goal is to make them intentional.

## 💻 Code Example

Save this as `safe_debug_logging_example.py` and run it with `python safe_debug_logging_example.py`.

```python
from __future__ import annotations

import logging


LOGGER = logging.getLogger("support_debug")


def redact_identifier(identifier: str) -> str:
    compact = identifier.strip()
    if len(compact) <= 4:
        return "***"
    return f"{compact[:2]}***{compact[-2:]}"


def choose_escalation_lane(ticket_id: str, priority: str, has_private_note: bool) -> str:
    safe_ticket = redact_identifier(ticket_id)
    normalized_priority = priority.strip().lower()
    LOGGER.debug("evaluating ticket=%s priority=%s", safe_ticket, normalized_priority)

    if has_private_note:
        LOGGER.debug("ticket=%s routed to privacy review", safe_ticket)
        return "privacy-review"
    if normalized_priority in {"critical", "urgent"}:
        LOGGER.debug("ticket=%s routed to urgent lane", safe_ticket)
        return "urgent"
    LOGGER.debug("ticket=%s routed to normal lane", safe_ticket)
    return "normal"


def test_debug_logs_redact_ticket_identifier(caplog) -> None:
    import logging

    caplog.set_level(logging.DEBUG, logger="support_debug")

    lane = choose_escalation_lane("TICKET-12345", " urgent ", False)

    assert lane == "urgent"
    output = caplog.text
    assert "TI***45" in output
    assert "TICKET-12345" not in output


def test_private_note_takes_privacy_lane(caplog) -> None:
    import logging

    caplog.set_level(logging.DEBUG, logger="support_debug")

    lane = choose_escalation_lane("ABCD", "critical", True)

    assert lane == "privacy-review"
    assert "ABCD" not in caplog.text
    assert "***" in caplog.text


def test_normal_priority_uses_normal_lane() -> None:
    assert choose_escalation_lane("TICKET-200", "normal", False) == "normal"


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__]))
```

This example tests the log behavior directly. That may feel unusual, but it is useful when logs are part of debugging and safety.

For interactive local debugging, Python also provides `pdb` and `breakpoint()`. Use them deliberately, remove or gate them before committing, and do not place them in code paths that CI or users will run.

## ⚠️ Common Mistakes

- Logging raw tokens, emails, customer names, or full ticket IDs.
- Leaving `breakpoint()` in committed code.
- Using `print()` as permanent observability.
- Adding so many logs that the important signal disappears.
- Treating debug logs as tests instead of writing assertions.

## 💡 Reminder

If a log line would be embarrassing in a public issue, rewrite it before sharing or committing it.

## 🧼 Clean-Code Lens

- Use named loggers instead of global print noise.
- Redact identifiers before they reach log messages.
- Test security-sensitive log behavior with `caplog` or equivalent capture tools.
- Keep debug details focused on decisions and branches.
- Prefer breakpoints for short local inspection, not permanent behavior.

## 🧪 Practice Tasks

1. Add a debug log for invalid priority handling, but redact the ticket ID.
2. Add a test proving a short identifier is never printed raw.
3. Replace a `print()` experiment with a logger call.
4. Write a checklist for removing temporary breakpoints before commit.
5. Decide which values in your own projects should never appear in logs.

## ✅ Knowledge Check

1. What is the difference between debug logging and a breakpoint?
2. Why can debugging output become a security issue?
3. Why does the example test the content of logs?
4. When is `breakpoint()` appropriate?
5. What should a useful debug log describe?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: record events, pause execution, local inspection
END

CHECK 2
BEGIN
  KEYWORDS: secrets, private data, shared artifacts
END

CHECK 3
BEGIN
  KEYWORDS: redaction, regression, safety
END

CHECK 4
BEGIN
  KEYWORDS: local interactive debugging, not CI, remove or gate
END

CHECK 5
BEGIN
  KEYWORDS: branch decision, safe identifier, no raw private data
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: logging](https://docs.python.org/3.14/library/logging.html)
- [Official Python 3.14 documentation: pdb](https://docs.python.org/3.14/library/pdb.html)
- [Official Python 3.14 documentation: built-in breakpoint](https://docs.python.org/3.14/library/functions.html#breakpoint)
- [Official pytest documentation: caplog fixture](https://docs.pytest.org/en/stable/how-to/logging.html#caplog-fixture)

## 🧭 Takeaways

- Debugging visibility must be balanced with privacy.
- Logs should explain decisions without exposing raw sensitive values.
- Breakpoints are for deliberate local inspection.
- Tests can protect debugging output from accidental leaks.
