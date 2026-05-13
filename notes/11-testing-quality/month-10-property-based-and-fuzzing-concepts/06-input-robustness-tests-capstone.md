# Input Robustness Tests Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small local input-robustness test suite.
- Combine example tests, regression tests, and Hypothesis properties.
- Validate fictional support-ticket intake data safely.
- Run the capstone in demo mode or explicit test mode.

## 🧠 Layman Explanation

This capstone is a stress desk for a support-ticket intake function. People may type blank titles, unusual tags, uppercase priorities, long notes, or strange spacing. The intake code should clean valid data, reject invalid data clearly, and avoid leaking private details.

The tests check one clear promise: generated input may be messy, but output and errors must stay controlled.

> Key mental model: robust intake code turns messy input into either safe data or safe rejection.

## 🌍 Why This Matters

Input boundaries are where many bugs begin. Teams need confidence that validators, normalizers, and parsers can handle expected values, edge cases, and surprising generated data.

This capstone stays within defensive boundaries:

- No live API calls.
- No network scanning.
- No shell execution.
- No real customer records.
- No real secrets.
- No private filesystem access.

The code uses fictional ticket data and local generated tests only.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility | Professional Habit |
|---|---|---|
| `TicketInput` | Holds raw user-facing fields | Keep boundary data explicit |
| `PreparedTicket` | Holds cleaned safe data | Separate raw input from trusted output |
| `prepare_ticket()` | Validates and normalizes | Reject invalid data with public errors |
| Example tests | Document known behavior | Preserve readability |
| Property tests | Explore many generated values | Protect broad rules |
| `--test` mode | Runs capstone verification | Keep demo and tests separate |

The capstone uses Hypothesis for generated inputs and named tests for examples that humans should remember.

## 💻 Complete Capstone

Save this as `input_robustness_capstone.py`. Run the demo with `python input_robustness_capstone.py`. Run tests with `python input_robustness_capstone.py --test`.

```python
from __future__ import annotations

import argparse
from dataclasses import dataclass

from hypothesis import given, settings, strategies as st


ALLOWED_PRIORITIES = {"low", "normal", "high", "urgent"}
MAX_TITLE_LENGTH = 80
MAX_NOTE_LENGTH = 240
MAX_TAGS = 5


@dataclass(frozen=True)
class TicketInput:
    title: str
    priority: str
    tags: tuple[str, ...]
    customer_note: str


@dataclass(frozen=True)
class PreparedTicket:
    title: str
    priority: str
    tags: tuple[str, ...]
    customer_note: str


def collapse_spaces(text: str) -> str:
    return " ".join(text.strip().split())


def normalize_tag(raw_tag: str) -> str:
    cleaned = raw_tag.strip().lower().replace(" ", "-")
    normalized = "".join(character for character in cleaned if character.isalnum() or character == "-")
    return normalized[:24].strip("-")


def public_error(message: str) -> ValueError:
    return ValueError(message)


def prepare_ticket(raw_ticket: TicketInput) -> PreparedTicket:
    title = collapse_spaces(raw_ticket.title)
    note = collapse_spaces(raw_ticket.customer_note)
    priority = raw_ticket.priority.strip().lower()

    if not title:
        raise public_error("ticket title is required")
    if len(title) > MAX_TITLE_LENGTH:
        raise public_error("ticket title is too long")
    if priority not in ALLOWED_PRIORITIES:
        raise public_error("unknown priority")
    if len(note) > MAX_NOTE_LENGTH:
        raise public_error("customer note is too long")
    if len(raw_ticket.tags) > MAX_TAGS:
        raise public_error("too many tags")

    tags = tuple(tag for tag in (normalize_tag(raw_tag) for raw_tag in raw_ticket.tags) if tag)
    if len(set(tags)) != len(tags):
        raise public_error("duplicate tags are not allowed")

    return PreparedTicket(title=title, priority=priority, tags=tags, customer_note=note)


def demo_ticket() -> TicketInput:
    return TicketInput(
        title="  Cannot reset password   ",
        priority=" HIGH ",
        tags=("Account Access", "Login"),
        customer_note="  Fictional user cannot complete reset.  ",
    )


def run_demo() -> int:
    prepared = prepare_ticket(demo_ticket())
    print(f"PASS: {prepared.priority} ticket '{prepared.title}' with tags {', '.join(prepared.tags)}")
    return 0


ticket_text = st.text(min_size=0, max_size=120)
priority_text = st.text(min_size=0, max_size=20)
tag_text = st.text(min_size=0, max_size=32)
tag_list = st.lists(tag_text, min_size=0, max_size=7).map(tuple)
ticket_inputs = st.builds(
    TicketInput,
    title=ticket_text,
    priority=priority_text,
    tags=tag_list,
    customer_note=st.text(min_size=0, max_size=300),
)


def test_demo_ticket_is_prepared() -> None:
    prepared = prepare_ticket(demo_ticket())

    assert prepared.title == "Cannot reset password"
    assert prepared.priority == "high"
    assert prepared.tags == ("account-access", "login")


def test_blank_title_regression_is_rejected() -> None:
    ticket = TicketInput(title="   ", priority="normal", tags=(), customer_note="")

    try:
        prepare_ticket(ticket)
    except ValueError as error:
        assert str(error) == "ticket title is required"
    else:
        raise AssertionError("blank title should be rejected")


def test_duplicate_tags_regression_is_rejected() -> None:
    ticket = TicketInput(title="Need help", priority="normal", tags=("Billing", "billing"), customer_note="")

    try:
        prepare_ticket(ticket)
    except ValueError as error:
        assert str(error) == "duplicate tags are not allowed"
    else:
        raise AssertionError("duplicate tags should be rejected")


@settings(max_examples=80)
@given(ticket_inputs)
def test_prepare_ticket_accepts_or_rejects_with_public_rules(raw_ticket: TicketInput) -> None:
    expected_errors = {
        "ticket title is required",
        "ticket title is too long",
        "unknown priority",
        "customer note is too long",
        "too many tags",
        "duplicate tags are not allowed",
    }

    try:
        prepared = prepare_ticket(raw_ticket)
    except ValueError as error:
        assert str(error) in expected_errors
        assert "C:\\" not in str(error)
        assert "/home/" not in str(error)
        assert "token" not in str(error).lower()
    else:
        assert prepared.title
        assert prepared.title == prepared.title.strip()
        assert len(prepared.title) <= MAX_TITLE_LENGTH
        assert prepared.priority in ALLOWED_PRIORITIES
        assert len(prepared.customer_note) <= MAX_NOTE_LENGTH
        assert len(prepared.tags) <= MAX_TAGS
        assert len(set(prepared.tags)) == len(prepared.tags)
        for tag in prepared.tags:
            assert tag == tag.strip("-")
            assert len(tag) <= 24
            assert all(character.isalnum() or character == "-" for character in tag)


@settings(max_examples=40)
@given(st.sampled_from(tuple(ALLOWED_PRIORITIES)), ticket_text)
def test_valid_priorities_are_normalized(priority: str, title: str) -> None:
    usable_title = collapse_spaces(title) or "Fallback title"
    ticket = TicketInput(title=usable_title, priority=priority.upper(), tags=(), customer_note="")

    assert prepare_ticket(ticket).priority == priority


def run_tests() -> int:
    import pytest

    return pytest.main([__file__])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Input robustness tests capstone")
    parser.add_argument("--test", action="store_true", help="run capstone tests")
    args = parser.parse_args(argv)
    if args.test:
        return run_tests()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
```

## ⚠️ Common Mistakes

- Letting generated inputs call real services or read real user files.
- Testing only successful prepared tickets and not planned rejection.
- Returning raw exception details that expose paths, tokens, or private data.
- Allowing unbounded tag, title, or note lengths.
- Forgetting regression tests for generated failures that already happened once.

## 💡 Reminder

Input robustness means both good data and bad data are handled intentionally.

## 🧼 Clean-Code Lens

- Keep raw input and prepared output as separate data classes.
- Normalize text in small helper functions.
- Use public-safe error messages.
- Bound generated sizes and example counts.
- Combine example, regression, and property tests instead of relying on one style.

## 🧪 Practice Tasks

1. Add an allowed priority called `"blocked"` and update the tests.
2. Add a regression test for a tag containing only punctuation.
3. Add a rule that rejects customer notes containing the word `"password"`.
4. Lower `MAX_TAGS` to `3` and inspect which tests need to change.
5. Write a short README section explaining how to run `--test`.

## ✅ Knowledge Check

1. Why does the capstone separate `TicketInput` from `PreparedTicket`?
2. Why does the property accept either valid output or a known public error?
3. Why are generated input sizes bounded?
4. Why does the capstone include named regression tests?
5. What privacy checks appear in the property test?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: raw boundary, cleaned output, trust separation
END

CHECK 2
BEGIN
  KEYWORDS: invalid input allowed, planned rejection, no crash
END

CHECK 3
BEGIN
  KEYWORDS: runtime, readability, resource control
END

CHECK 4
BEGIN
  KEYWORDS: known bug, human-readable, future protection
END

CHECK 5
BEGIN
  KEYWORDS: no absolute paths, no token text, public errors
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Hypothesis official documentation: quickstart](https://hypothesis.readthedocs.io/en/latest/quickstart.html)
- [Hypothesis official documentation: settings](https://hypothesis.readthedocs.io/en/latest/reference/api.html#hypothesis.settings)
- [Official pytest documentation: how to invoke pytest](https://docs.pytest.org/en/stable/how-to/usage.html)

## 🧭 Takeaways

- Robust input code returns safe cleaned data or safe rejection.
- Property tests are strongest when paired with examples and regression tests.
- Fuzzing concepts must stay local, defensive, bounded, and authorized.
- Generated tests need budgets, clear properties, and privacy-aware reporting.
