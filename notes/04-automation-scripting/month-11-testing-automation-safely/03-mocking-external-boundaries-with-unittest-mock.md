# Mocking External Boundaries With unittest.mock

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain when `unittest.mock` is useful for automation tests.
- Use `Mock`, `create_autospec`, and `patch` for narrow boundaries.
- Simulate success, failure, and retry-like behavior.
- Avoid patching the wrong namespace.
- Keep mocks strict enough to catch broken calls.

## 🧠 Layman Explanation

Mocking is like putting a clipboard-wielding inspector where a real service would normally stand. The inspector does not send the email or call the API. It records what your code tried to do, returns the answer you prepared, and lets the test check the interaction.

> Key mental model: mock the edge of your program, not the heart of your program.

## 🌍 Why This Matters

Automation scripts often call services that should not run during tests: email gateways, subprocess runners, API clients, document converters, and job schedulers. `unittest.mock` lets you replace those edges inside a test scope. Used carefully, mocks make tests fast and safe. Used carelessly, they can hide design problems or prove only that the mock was configured.

## 📚 Concept Walkthrough

| Tool | What It Does | Automation Example |
|---|---|---|
| `Mock` | Records calls and returns configured values | fake sender client |
| `side_effect` | Raises errors or returns changing values | first call fails, second succeeds |
| `create_autospec` | Builds a stricter mock from a real interface | catch wrong method arguments |
| `patch` | Replaces a looked-up name temporarily | replace a module-level client factory |
| `assert_called_once_with` | Checks exact interaction | verify recipient and payload |

Mocking works best when your production code already has a clear boundary. If the script mixes validation, formatting, transport, and filesystem writes in one function, mocking becomes noisy.

## 💻 Code Example

```python
from __future__ import annotations

import unittest
from dataclasses import dataclass
from unittest.mock import Mock, create_autospec


@dataclass(frozen=True)
class DeliveryResult:
    status: str
    detail: str


class NotificationClient:
    def send(self, recipient: str, subject: str, body: str) -> DeliveryResult:
        raise NotImplementedError


def deliver_review_alert(client: NotificationClient, recipient: str, issue_count: int) -> DeliveryResult:
    if "@" not in recipient:
        return DeliveryResult("blocked", "invalid recipient")
    if issue_count < 1:
        return DeliveryResult("skipped", "nothing to send")

    subject = "Automation review needed"
    body = f"{issue_count} automation issue(s) need review."
    return client.send(recipient, subject, body)


class MockBoundaryTests(unittest.TestCase):
    def test_client_receives_clean_payload(self) -> None:
        client = create_autospec(NotificationClient, instance=True)
        client.send.return_value = DeliveryResult("sent", "accepted")

        result = deliver_review_alert(client, "ops@example.com", 2)

        self.assertEqual(result.status, "sent")
        client.send.assert_called_once_with(
            "ops@example.com",
            "Automation review needed",
            "2 automation issue(s) need review.",
        )

    def test_invalid_recipient_does_not_call_client(self) -> None:
        client = create_autospec(NotificationClient, instance=True)

        result = deliver_review_alert(client, "bad-recipient", 2)

        self.assertEqual(result.status, "blocked")
        client.send.assert_not_called()

    def test_transport_failure_can_be_simulated(self) -> None:
        client = create_autospec(NotificationClient, instance=True)
        client.send.side_effect = TimeoutError("gateway timeout")

        with self.assertRaises(TimeoutError):
            deliver_review_alert(client, "ops@example.com", 2)

    def test_simple_mock_can_record_low_risk_callback(self) -> None:
        callback = Mock()
        callback("prepared", files=3)

        callback.assert_called_once_with("prepared", files=3)


if __name__ == "__main__":
    unittest.main()
```

The strict mock is built from `NotificationClient`, so calling `send` with the wrong number of arguments fails like the real interface would fail. That makes the test safer than a loose mock that accepts almost anything.

## ⚠️ Common Mistakes

- Mocking internal helper functions instead of testing real logic.
- Using loose mocks that accept misspelled methods.
- Patching where an object is defined instead of where the code under test looks it up.
- Testing mock setup more than business behavior.
- Ignoring failure behavior such as timeouts and blocked inputs.

## 💡 Reminder

Use mocks to isolate external boundaries, then keep the core decision logic real.

## 🧼 Clean-Code Lens

- Prefer `create_autospec` when mocking a known interface.
- Assert important arguments, not every incidental implementation detail.
- Use `assert_not_called` for blocked dangerous paths.
- Simulate exceptions for reliability tests.
- Keep one test focused on one behavior.

## 🧪 Practice Tasks

1. Add a `priority` argument to the alert body and update the mock assertion.
2. Add a test for `issue_count=0` and assert the client is not called.
3. Use `side_effect` with two values to simulate retry behavior.
4. Create a strict mock for a `CommandRunner` interface.
5. Write a note explaining where you would patch a module-level `build_client` function.

## ✅ Knowledge Check

1. Why is `create_autospec` safer than a loose `Mock`?
2. What does `assert_not_called` prove in a blocked-path test?
3. Why should mocks usually sit at external boundaries?
4. What behavior does `side_effect` help test?
5. Why does patch location matter?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: create_autospec, side_effect, assert_called_once_with, assert_not_called
  WATCH: loose mock, wrong namespace, mocked internals, missing failure branch
  REVIEW: valid send, invalid recipient, timeout simulation, skipped delivery
END
```

## 🔗 Resources

- [Official Python 3.14 `unittest.mock` documentation](https://docs.python.org/3.14/library/unittest.mock.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- `unittest.mock` is strongest at external boundaries.
- Strict mocks catch call-shape mistakes earlier.
- Blocked paths should prove that risky clients were not called.
