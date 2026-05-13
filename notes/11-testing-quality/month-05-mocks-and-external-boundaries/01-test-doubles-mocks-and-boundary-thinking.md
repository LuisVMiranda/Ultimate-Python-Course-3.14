# Test Doubles, Mocks, And Boundary Thinking

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain external boundaries in everyday language.
- Choose between a fake, stub, mock, and real dependency.
- Test code that depends on another object without calling a real service.
- Review boundary tests for privacy, clarity, and useful confidence.

## 🧠 Layman Explanation

Imagine practicing a job interview with a friend instead of calling a real employer every time you want feedback. Your friend is not the real employer, but they can act like the employer in the small ways your practice needs.

A test double is that friend. It stands in for something outside your code so the test can stay fast, local, predictable, and safe.

> Key mental model: a test double replaces an outside dependency only enough to prove your code's behavior.

## 🌍 Why This Matters

Professional Python code often talks to APIs, databases, payment systems, message queues, email gateways, time sources, or operating-system state. Tests that hit those real systems are slow, fragile, expensive, and sometimes unsafe.

Good tests separate the code you own from the boundaries you depend on. That helps teams ship changes without waiting on the network, leaking secrets, or breaking shared staging data.

## 📚 Concept Walkthrough

| Term | Plain Meaning | Practical Use |
|---|---|---|
| Boundary | The edge where your code talks to something external | API client, file system, clock, email sender |
| Fake | A small working substitute | In-memory repository or fake transport |
| Stub | A substitute that returns prepared answers | Always return one JSON payload |
| Mock | A substitute that records how it was called | Assert an email sender was called once |
| Patch | Temporarily replace a looked-up name | Replace a function for one test |

Use the simplest double that proves the behavior. Many tests need a fake object, not a full mock.

## 💻 Code Example

Save this as `test_boundary_fake.py`. Run it with `python test_boundary_fake.py` or `pytest test_boundary_fake.py`.

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

import pytest


class JsonTransport(Protocol):
    def get_json(self, url: str) -> dict[str, Any]:
        """Return decoded JSON for a URL-shaped request."""


@dataclass(frozen=True)
class TicketStatus:
    ticket_id: str
    status: str


class FakeTransport:
    def __init__(self, responses: dict[str, dict[str, Any]]) -> None:
        self.responses = responses
        self.requested_urls: list[str] = []

    def get_json(self, url: str) -> dict[str, Any]:
        self.requested_urls.append(url)
        if url not in self.responses:
            raise LookupError("fake transport has no response for this URL")
        return self.responses[url]


def load_ticket_status(ticket_id: str, transport: JsonTransport) -> TicketStatus:
    if not ticket_id or "/" in ticket_id:
        raise ValueError("ticket_id must be a simple non-empty identifier")

    url = f"https://support.example.invalid/tickets/{ticket_id}"
    payload = transport.get_json(url)

    if payload.get("id") != ticket_id:
        raise ValueError("response id did not match the requested ticket")
    if payload.get("status") not in {"open", "waiting", "closed"}:
        raise ValueError("response status is not recognized")

    return TicketStatus(ticket_id=ticket_id, status=str(payload["status"]))


def test_loads_ticket_status_with_fake_transport() -> None:
    fake = FakeTransport(
        {
            "https://support.example.invalid/tickets/T-100": {
                "id": "T-100",
                "status": "open",
            }
        }
    )

    result = load_ticket_status("T-100", fake)

    assert result == TicketStatus(ticket_id="T-100", status="open")
    assert fake.requested_urls == ["https://support.example.invalid/tickets/T-100"]


def test_rejects_unsafe_ticket_identifier() -> None:
    fake = FakeTransport({})

    with pytest.raises(ValueError, match="simple"):
        load_ticket_status("../secrets", fake)

    assert fake.requested_urls == []


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

This example does not call the network. The fake transport is enough because the lesson is testing URL construction, identifier validation, response validation, and the returned domain object.

## ⚠️ Common Mistakes

- Using a real service in a unit test when a fake object would prove the behavior.
- Mocking every helper function and ending up with tests that only check implementation details.
- Letting fake payloads contain real customer names, tokens, emails, or production URLs.
- Forgetting to test invalid values before the external boundary is called.

## 💡 Reminder

Mock the boundary, not the whole program.

## 🧼 Clean-Code Lens

- Pass dependencies as arguments when that makes testing clearer.
- Keep boundary code small and named.
- Validate inputs before sending them to external systems.
- Use fictional fixture data.
- Assert both the result and the important boundary interaction.

## 🧪 Practice Tasks

1. Add a fake response with status `closed` and test the returned `TicketStatus`.
2. Add a test for an unknown status such as `deleted`.
3. Replace `FakeTransport` with a smaller stub that always returns the same payload.
4. Explain which tests should check `requested_urls` and which should not.
5. List two private values that should never appear in fake API test data.

## ✅ Knowledge Check

1. What is an external boundary?
2. Why is a fake transport safer than a live API call in a beginner test?
3. What behavior does `test_rejects_unsafe_ticket_identifier()` protect?
4. When might checking the requested URL be useful?
5. What is one sign that a test is over-mocked?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: outside dependency, API, file system, clock, collaborator
END

CHECK 2
BEGIN
  KEYWORDS: deterministic, no network, no cost, no secrets, fast feedback
END

CHECK 3
BEGIN
  KEYWORDS: validate before boundary, path-like input, no fake request
END

CHECK 4
BEGIN
  KEYWORDS: API route contract, identifier encoding, request construction
END

CHECK 5
BEGIN
  KEYWORDS: many implementation assertions, brittle, behavior unclear
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest.mock](https://docs.python.org/3.14/library/unittest.mock.html)
- [Official Python 3.14 documentation: typing.Protocol](https://docs.python.org/3.14/library/typing.html#typing.Protocol)
- [Official pytest documentation: monkeypatch](https://docs.pytest.org/en/stable/how-to/monkeypatch.html)

## 🧭 Takeaways

- External boundaries make tests slower and riskier if they are not isolated.
- A fake object can often teach better design than a complicated mock.
- Boundary tests should use fictional, privacy-safe data.
- Validate dangerous input before calling the dependency.
