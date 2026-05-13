# Test Doubles For Files, Clocks, And Transports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a test double is in everyday language.
- Replace risky files, clocks, and transports with controlled objects.
- Design simple fakes without overusing mocks.
- Test automation behavior without network access or real waiting.
- Keep fake data realistic but private.

## 🧠 Layman Explanation

A test double is a stand-in. A movie actor may use a stunt double for a dangerous scene. In software, your script can use a fake notifier, fake clock, or fake file list so the test proves behavior without sending real messages or touching real folders.

> Key mental model: use a test double when the real thing is slow, private, unpredictable, expensive, or dangerous.

## 🌍 Why This Matters

Automation often depends on the current time, filesystem state, email delivery, APIs, or shell commands. Those dependencies make tests flaky if they are real. Professional automation designs pass those boundaries into functions so tests can provide safe replacements.

## 📚 Concept Walkthrough

| Test Double | Plain Meaning | Good Automation Use |
|---|---|---|
| Fake | Small working substitute | fake notifier storing sent messages |
| Stub | Returns a planned value | fake clock returning one timestamp |
| Spy | Records how it was called | transport that records recipients |
| Mock | Configurable assertion object | patched API client in a narrow test |
| Sandbox | Real but isolated environment | temporary workspace folder |

Use the simplest double that proves the behavior. A hand-built fake is often clearer for beginners than a heavily configured mock.

## 💻 Code Example

```python
from __future__ import annotations

import unittest
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class Alert:
    recipient: str
    subject: str
    body: str


class FakeClock:
    def __init__(self, fixed_time: datetime) -> None:
        self.fixed_time = fixed_time

    def now(self) -> datetime:
        return self.fixed_time


class FakeNotifier:
    def __init__(self) -> None:
        self.sent: list[Alert] = []

    def send(self, alert: Alert) -> None:
        if "\n" in alert.subject:
            raise ValueError("subject must stay on one line")
        self.sent.append(alert)


def build_daily_alert(clock: FakeClock, recipient: str, issue_count: int) -> Alert:
    if "@" not in recipient:
        raise ValueError("recipient must look like an email address")
    today = clock.now().date().isoformat()
    subject = f"Automation report for {today}"
    body = f"{issue_count} item(s) need review."
    return Alert(recipient, subject, body)


def send_daily_alert(clock: FakeClock, notifier: FakeNotifier, recipient: str, issue_count: int) -> None:
    alert = build_daily_alert(clock, recipient, issue_count)
    notifier.send(alert)


class TestDoubleTests(unittest.TestCase):
    def test_fake_clock_makes_subject_predictable(self) -> None:
        clock = FakeClock(datetime(2026, 5, 4, 12, 0, tzinfo=timezone.utc))
        notifier = FakeNotifier()

        send_daily_alert(clock, notifier, "ops@example.com", 3)

        self.assertEqual(notifier.sent[0].subject, "Automation report for 2026-05-04")
        self.assertEqual(notifier.sent[0].recipient, "ops@example.com")

    def test_invalid_recipient_blocks_before_transport(self) -> None:
        clock = FakeClock(datetime(2026, 5, 4, 12, 0, tzinfo=timezone.utc))
        notifier = FakeNotifier()

        with self.assertRaises(ValueError):
            send_daily_alert(clock, notifier, "not-an-email", 3)

        self.assertEqual(notifier.sent, [])

    def test_fake_notifier_keeps_private_delivery_local(self) -> None:
        clock = FakeClock(datetime(2026, 5, 4, 12, 0, tzinfo=timezone.utc))
        notifier = FakeNotifier()

        send_daily_alert(clock, notifier, "qa@example.com", 0)

        self.assertIn("0 item", notifier.sent[0].body)


if __name__ == "__main__":
    unittest.main()
```

The code uses no network, no sleep, and no real mailbox. The fake objects make the important behavior visible.

## ⚠️ Common Mistakes

- Creating mocks for simple data that a small fake would explain better.
- Letting tests depend on the real current date.
- Using personal email addresses, customer names, or private paths in fixtures.
- Testing that a fake works instead of testing the automation decision.
- Making fakes less strict than the real boundary.

## 💡 Reminder

Good test doubles are small, realistic enough, and strict about the same safety rules as the real boundary.

## 🧼 Clean-Code Lens

- Inject clocks, transports, and runners instead of importing them deep inside logic.
- Keep fake data synthetic and clearly non-private.
- Let fakes record actions in structured lists.
- Validate input before calling a transport.
- Avoid sleeps in tests; inject time instead.

## 🧪 Practice Tasks

1. Add a fake transport failure and verify no second message is sent.
2. Add a `severity` field to `Alert` and validate allowed values.
3. Create a fake file manifest object with two files and one blocked path.
4. Rewrite the fake clock as a simple function and compare readability.
5. Write a test that proves newline characters are rejected in the subject.

## ✅ Knowledge Check

1. When is a fake clearer than a mock?
2. Why should a test avoid the real current time?
3. What does the fake notifier record?
4. Why does invalid recipient handling happen before delivery?
5. What privacy risk appears in test fixtures?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: fake clock, fake notifier, synthetic data, strict validation
  WATCH: live network, real time, private fixtures, weak fake behavior
  REVIEW: sent list, invalid recipient branch, predictable subject
END
```

## 🔗 Resources

- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Test doubles replace risky or unpredictable dependencies.
- Injected clocks and transports make automation tests deterministic.
- Synthetic fixtures protect privacy while still teaching realistic workflows.
