# Small Fixtures And Arrange Steps

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain fixtures in everyday language.
- Use `@pytest.fixture` for reusable arrange steps.
- Return fresh test data instead of shared mutable state.
- Keep fixtures small and behavior-focused.
- Recognize when a fixture makes tests harder to read.

## 🧠 Layman Explanation

A fixture prepares the table before the test eats the meal. It creates the known starting point: a sample object, a fake service, a temporary setting, or a helper factory.

The fixture should not be mysterious. A reader should still understand what the test depends on.

> Key mental model: a fixture is reusable setup with a name that explains the context.

## 🌍 Why This Matters

As test suites grow, repeated arrange code becomes noisy. But hiding too much setup makes tests confusing. Professional suites use fixtures to remove boring repetition while keeping important facts visible.

| Fixture Use | Good Sign | Warning Sign |
|---|---|---|
| Sample object | reused in many tests | mutated by one test and reused by another |
| Factory function | creates fresh variants | hides important defaults |
| Fake dependency | avoids external services | behaves unlike the real boundary |
| Temporary context | cleanup is automatic | scope is too broad |

## 📚 Concept Walkthrough

In pytest, a fixture is a function decorated with `@pytest.fixture`. A test asks for it by naming it as a parameter.

| Fixture Pattern | Meaning | Use When |
|---|---|---|
| value fixture | returns one ready object | object is immutable or not mutated |
| factory fixture | returns a function that builds objects | tests need variants |
| dependency fixture | returns a fake collaborator | external behavior must be isolated |

For beginners, factory fixtures are often safer than shared mutable objects because each test can ask for a new object.

## 💻 Code Example: Fresh Ticket Fixtures

Save this as `test_ticket_fixtures.py`. Run it with `python test_ticket_fixtures.py` or with `pytest test_ticket_fixtures.py`.

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import pytest


@dataclass
class SupportTicket:
    code: str
    category: str
    tags: list[str]


def add_tag(ticket: SupportTicket, raw_tag: str) -> None:
    cleaned = raw_tag.strip().lower()
    if not cleaned:
        raise ValueError("tag is required")
    if cleaned not in ticket.tags:
        ticket.tags.append(cleaned)


def summarize_ticket(ticket: SupportTicket) -> str:
    tags = ", ".join(sorted(ticket.tags)) if ticket.tags else "no tags"
    return f"{ticket.code} [{ticket.category}] - {tags}"


@pytest.fixture
def make_ticket() -> Callable[..., SupportTicket]:
    def factory(
        code: str = "TICKET-100",
        category: str = "billing",
        tags: list[str] | None = None,
    ) -> SupportTicket:
        return SupportTicket(code=code, category=category, tags=list(tags or []))

    return factory


def test_adds_clean_tag(make_ticket: Callable[..., SupportTicket]) -> None:
    ticket = make_ticket(tags=["new"])

    add_tag(ticket, " Follow-Up ")

    assert ticket.tags == ["new", "follow-up"]


def test_does_not_duplicate_existing_tag(make_ticket: Callable[..., SupportTicket]) -> None:
    ticket = make_ticket(tags=["urgent"])

    add_tag(ticket, "urgent")

    assert ticket.tags == ["urgent"]


def test_rejects_blank_tag(make_ticket: Callable[..., SupportTicket]) -> None:
    ticket = make_ticket()

    with pytest.raises(ValueError, match="tag is required"):
        add_tag(ticket, "  ")


def test_summarizes_ticket_with_sorted_tags(make_ticket: Callable[..., SupportTicket]) -> None:
    ticket = make_ticket(code="TICKET-200", category="technical", tags=["vip", "callback"])

    assert summarize_ticket(ticket) == "TICKET-200 [technical] - callback, vip"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

The fixture returns a factory. Each test creates a fresh `SupportTicket`, so one test cannot accidentally leak tags into another.

## ⚠️ Common Mistakes

- Creating a huge fixture that hides the important starting state.
- Sharing a mutable list or object across tests.
- Naming fixtures after implementation details instead of context.
- Letting fixtures perform network calls or load private files.
- Using fixture scope before understanding test independence.

## 💡 Reminder

Fixtures should make tests easier to read, not merely shorter.

## 🧼 Clean-Code Lens

- Use fixtures for repeated arrange steps, not assertions.
- Prefer fresh objects for mutable data.
- Keep fake data fictional and minimal.
- Avoid broad fixture scopes until the suite needs them.
- Use type hints when a factory fixture would otherwise feel unclear.

## 🧪 Practice Tasks

1. Add a fixture factory option for a `"support"` category.
2. Add a test for a ticket with no tags.
3. Add a test that proves two tickets from the fixture do not share the same tag list.
4. Rename the fixture if you can find a clearer context name.
5. Write a note describing which setup details should remain visible inside each test.

## ✅ Knowledge Check

1. How does a pytest test request a fixture?
2. Why does this lesson use a factory fixture instead of one shared ticket?
3. What is the arrange step in `test_adds_clean_tag()`?
4. Why should fixtures avoid real files or real external services in beginner examples?
5. What is one sign a fixture has become too clever?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: support option, no-tag case, independence check
  REVIEW: fixture name, visible setup facts
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: parameter name, fresh mutable state, prepare ticket, safe isolation, hidden context
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: typing](https://docs.python.org/3.14/library/typing.html)
- [Official pytest documentation: about fixtures](https://docs.pytest.org/en/latest/explanation/fixtures.html)
- [Official pytest documentation: how to use fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html)

## 🧭 Takeaways

- Fixtures are named setup helpers.
- Factory fixtures are useful when tests need fresh mutable objects.
- Good fixtures reduce repetition while preserving test clarity.
- Keep beginner fixtures local, deterministic, and privacy-safe.
