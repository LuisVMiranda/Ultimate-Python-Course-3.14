# Mocking Collaborators With unittest.mock

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a mock records.
- Use `Mock` with a specification to catch wrong collaborator usage.
- Assert important calls without checking every internal step.
- Avoid mock assertions that make tests brittle.

## 🧠 Layman Explanation

A mock is like a receptionist who writes down who called, what they asked for, and what answer was given. After the test runs, you can inspect that record.

That does not mean every conversation needs a receptionist. Use a mock when the call itself is part of the behavior you care about.

> Key mental model: a mock is useful when the conversation with the collaborator is the behavior under test.

## 🌍 Why This Matters

Many real systems send emails, publish messages, update dashboards, or notify another service. A test should not send the real email, but it may need to prove that the program asked the email gateway to send the correct message.

`unittest.mock` is part of the Python standard library. It works with `unittest`, pytest, and plain Python tests.

## 📚 Concept Walkthrough

| Mock Feature | Meaning | Good Use |
|---|---|---|
| `Mock()` | Object that records calls | Replace a collaborator |
| `spec_set=` | Restrict mock attributes to a real interface | Catch misspelled methods |
| `return_value` | Value returned when the mock is called | Simulate a successful gateway |
| `side_effect` | Exception or sequence returned across calls | Simulate failures or retries |
| `assert_called_once_with()` | Verify one exact call | Check a meaningful boundary command |

Prefer `spec` or `spec_set` for mocks that stand in for known interfaces. That keeps the test from inventing methods the real collaborator does not have.

## 💻 Code Example

Save this as `test_gateway_mock.py`. Run it with `python test_gateway_mock.py` or `pytest test_gateway_mock.py`.

```python
from __future__ import annotations

from dataclasses import dataclass
from unittest.mock import Mock

import pytest


class EmailGateway:
    def send_digest(self, recipient: str, subject: str, body: str) -> str:
        raise NotImplementedError


@dataclass(frozen=True)
class Digest:
    recipient: str
    open_tickets: int
    urgent_tickets: int


def build_digest_body(digest: Digest) -> str:
    return (
        f"Open tickets: {digest.open_tickets}\n"
        f"Urgent tickets: {digest.urgent_tickets}\n"
        "Review the urgent queue before the end of the shift."
    )


def notify_manager(gateway: EmailGateway, digest: Digest) -> str:
    if digest.open_tickets < 0 or digest.urgent_tickets < 0:
        raise ValueError("ticket counts cannot be negative")
    if digest.urgent_tickets > digest.open_tickets:
        raise ValueError("urgent tickets cannot exceed open tickets")

    subject = "Support queue digest"
    body = build_digest_body(digest)
    return gateway.send_digest(digest.recipient, subject, body)


def test_notifies_gateway_with_clear_digest() -> None:
    gateway = Mock(spec_set=EmailGateway)
    gateway.send_digest.return_value = "queued-001"

    result = notify_manager(
        gateway,
        Digest(recipient="manager@example.invalid", open_tickets=7, urgent_tickets=2),
    )

    assert result == "queued-001"
    gateway.send_digest.assert_called_once_with(
        "manager@example.invalid",
        "Support queue digest",
        "Open tickets: 7\nUrgent tickets: 2\nReview the urgent queue before the end of the shift.",
    )


def test_invalid_digest_does_not_call_gateway() -> None:
    gateway = Mock(spec_set=EmailGateway)

    with pytest.raises(ValueError, match="cannot exceed"):
        notify_manager(
            gateway,
            Digest(recipient="manager@example.invalid", open_tickets=1, urgent_tickets=3),
        )

    gateway.send_digest.assert_not_called()


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

The test checks one important interaction: the gateway receives the final message. It does not mock `build_digest_body()` because that helper is part of the code being tested.

## ⚠️ Common Mistakes

- Mocking the helper you actually need confidence in.
- Forgetting `spec_set`, then letting tests pass with misspelled method names.
- Asserting every tiny call instead of the boundary behavior.
- Using mocks to hide poor production design instead of improving dependency boundaries.

## 💡 Reminder

Mocks should make outside conversations visible, not make the tested code disappear.

## 🧼 Clean-Code Lens

- Keep the production function easy to call with a fake or mock collaborator.
- Validate data before the collaborator call.
- Assert that unsafe input does not reach the collaborator.
- Keep failure messages free of private payloads.
- Review whether the mock assertion describes a user-visible or system-visible behavior.

## 🧪 Practice Tasks

1. Add a test for `open_tickets=-1`.
2. Change the digest body and update only the test that cares about the gateway message.
3. Add a mock `side_effect` that raises `ConnectionError`.
4. Explain why `build_digest_body()` is not mocked in this lesson.
5. Try misspelling `send_digest` and observe how `spec_set` helps.

## ✅ Knowledge Check

1. What does a mock record?
2. Why does `spec_set=EmailGateway` improve the test?
3. Why does the invalid digest test assert `assert_not_called()`?
4. What is the danger of mocking too many internal helpers?
5. When is `side_effect` useful?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: calls, arguments, return configuration, interaction history
END

CHECK 2
BEGIN
  KEYWORDS: real interface, misspellings, missing methods, stricter mock
END

CHECK 3
BEGIN
  KEYWORDS: validate first, unsafe request stopped, no external side effect
END

CHECK 4
BEGIN
  KEYWORDS: brittle tests, implementation details, false confidence
END

CHECK 5
BEGIN
  KEYWORDS: exceptions, retries, changing responses, failure path
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest.mock](https://docs.python.org/3.14/library/unittest.mock.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official pytest documentation: how to write and report assertions](https://docs.pytest.org/en/stable/how-to/assert.html)

## 🧭 Takeaways

- `Mock` records how a collaborator was used.
- `spec_set` keeps mocks closer to real interfaces.
- Good mock tests check meaningful boundary behavior.
- Invalid data should not reach external collaborators.
