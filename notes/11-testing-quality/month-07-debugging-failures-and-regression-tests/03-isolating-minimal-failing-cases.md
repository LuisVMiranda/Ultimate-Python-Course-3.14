# Isolating Minimal Failing Cases

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Shrink a confusing bug into the smallest useful failing case.
- Separate setup noise from behavior that matters.
- Use helper builders without hiding the bug.
- Explain why minimal cases make fixes safer.

## 🧠 Layman Explanation

If a lamp does not turn on, you do not replace the entire house wiring first. You test the bulb, outlet, switch, and cord. A minimal failing case is the software version of testing the smallest part that still shows the problem.

Minimal does not mean unrealistic. It means every line in the test helps explain the failure.

> Key mental model: remove everything that does not help the bug fail.

## 🌍 Why This Matters

Large systems can fail for many reasons at once: bad data, time zones, file permissions, missing configuration, stale caches, or UI state. Isolation helps you avoid fixing a symptom while the real cause remains.

In code review, a small regression test is also easier for teammates to trust. It says, "This exact behavior was broken, and this exact check protects it."

## 📚 Concept Walkthrough

| Isolation Move | What You Remove | What You Keep |
|---|---|---|
| Replace database data | Slow storage setup | The specific values that trigger the bug. |
| Replace real clock | Current time dependency | The timestamp needed for the rule. |
| Replace network call | External service behavior | A fake response shape. |
| Use a builder | Repeated boring fields | The one field under test. |
| Name the scenario | Mystery setup | Clear bug intent. |

Isolation is not the same as mocking everything. If the bug lives in file handling, keep a file test. If it lives in formatting, test formatting directly.

## 💻 Code Example

Save this as `minimal_failing_case_example.py` and run it with `python minimal_failing_case_example.py`.

```python
from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str = "new"
    priority: str = "normal"
    customer_visible: bool = True


def ticket_for_test(**overrides: object) -> Ticket:
    base = Ticket(ticket_id="T-100")
    return replace(base, **overrides)


def should_notify_customer(ticket: Ticket) -> bool:
    status = ticket.status.strip().lower()
    priority = ticket.priority.strip().lower()
    if not ticket.customer_visible:
        return False
    if status in {"resolved", "internal"}:
        return False
    return priority in {"high", "urgent"}


def test_high_priority_open_ticket_notifies_customer() -> None:
    ticket = ticket_for_test(priority=" HIGH ")

    assert should_notify_customer(ticket) is True


def test_internal_ticket_does_not_notify_customer() -> None:
    ticket = ticket_for_test(status="internal", priority="urgent")

    assert should_notify_customer(ticket) is False


def test_hidden_ticket_does_not_notify_customer() -> None:
    ticket = ticket_for_test(customer_visible=False, priority="urgent")

    assert should_notify_customer(ticket) is False


def test_normal_priority_open_ticket_does_not_notify_customer() -> None:
    ticket = ticket_for_test(priority="normal")

    assert should_notify_customer(ticket) is False


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__]))
```

The builder keeps repeated defaults out of the way. Each test changes only the field that matters for the scenario.

## ⚠️ Common Mistakes

- Keeping a full imported record when one field triggers the bug.
- Hiding important values inside a clever helper.
- Mocking the exact function you are trying to test.
- Combining several bug theories into one oversized test.
- Removing the real boundary when the boundary is the bug.

## 💡 Reminder

Minimal means focused, not artificial. Keep the behavior that failed.

## 🧼 Clean-Code Lens

- Use builders for boring defaults, not for mystery.
- Let the test body show the meaningful difference.
- Keep assertions direct and behavior-focused.
- Normalize input in one obvious place.
- Prefer several small scenario tests over one giant "everything" test.

## 🧪 Practice Tasks

1. Add a test for `"urgent"` priority.
2. Add a test for `"resolved"` status with high priority.
3. Rename one test to make the behavior clearer.
4. Remove one unnecessary setup value from a test and confirm it still passes.
5. Write a sentence explaining why the builder is safe here.

## ✅ Knowledge Check

1. What is a minimal failing case?
2. Why can too much setup slow debugging?
3. What is the risk of hiding important values in a helper?
4. When should you keep a real file, network fake, or boundary in the test?
5. Why are multiple small tests often better than one large test?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: smallest useful input, still fails, clear cause
END

CHECK 2
BEGIN
  KEYWORDS: noise, distraction, false cause
END

CHECK 3
BEGIN
  KEYWORDS: unclear scenario, hidden behavior, review friction
END

CHECK 4
BEGIN
  KEYWORDS: boundary is the bug, realistic behavior, integration risk
END

CHECK 5
BEGIN
  KEYWORDS: focused assertions, readable scenarios, easier triage
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: unittest organizing test code](https://docs.python.org/3.14/library/unittest.html#organizing-test-code)
- [Official pytest documentation: fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html)

## 🧭 Takeaways

- Isolation removes noise while preserving the bug.
- Builders should make tests clearer, not magical.
- A minimal case makes both the fix and review safer.
- Keep the boundary when the boundary is what failed.
