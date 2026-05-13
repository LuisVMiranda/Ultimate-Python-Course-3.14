# Regression Suite Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small regression suite around realistic bug fixes.
- Protect normalization, privacy, ordering, and empty-input behavior.
- Run the capstone in demo mode or explicit test mode.
- Explain how each regression test maps to a past failure.

## 🧠 Layman Explanation

This capstone is a bug museum. Each test is a display case for a problem that used to happen: a blank status slipped through, private notes appeared in a public report, uppercase priorities sorted incorrectly, or output changed order from run to run.

The point is not to collect bugs for drama. The point is to make sure the same mistakes stay fixed.

> Key mental model: a regression suite turns past pain into future protection.

## 🌍 Why This Matters

Professional teams often improve existing systems by adding regression tests around the exact places users were hurt. This is especially important for support tools, reporting jobs, payment workflows, security checks, and anything that produces user-visible output.

The capstone uses fictional support tickets and local-only code. It does not call a network, use real secrets, write user folders, or require a live service.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility | Regression Protected |
|---|---|---|
| `Ticket` | Fictional local support record | Missing IDs and blank statuses are rejected. |
| `normalize_status()` | Status cleanup and validation | Human spacing and casing do not break valid statuses. |
| `public_summary()` | Privacy-safe report text | Private notes never appear in output. |
| `build_public_report()` | Stable report ordering | Output is deterministic for review and CI. |
| `--test` mode | Explicit verification path | Tests run only when requested. |

Each regression test should answer: "What old failure would this catch?"

## 💻 Complete Capstone

Save this as `regression_suite_capstone.py`. Run the demo with `python regression_suite_capstone.py`. Run tests with `python regression_suite_capstone.py --test`.

```python
from __future__ import annotations

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str
    priority: str
    public_title: str
    private_note: str = ""


ALLOWED_STATUSES = {"new", "in-progress", "blocked", "resolved"}
PRIORITY_WEIGHT = {"urgent": 0, "high": 1, "normal": 2, "low": 3}


def normalize_status(raw_status: str) -> str:
    normalized = raw_status.strip().lower().replace(" ", "-")
    if not normalized:
        raise ValueError("status is required")
    if normalized not in ALLOWED_STATUSES:
        raise ValueError("status is not recognized")
    return normalized


def normalize_priority(raw_priority: str) -> str:
    normalized = raw_priority.strip().lower()
    if normalized not in PRIORITY_WEIGHT:
        raise ValueError("priority is not recognized")
    return normalized


def validate_ticket(ticket: Ticket) -> None:
    if not ticket.ticket_id.strip():
        raise ValueError("ticket_id is required")
    if not ticket.public_title.strip():
        raise ValueError("public_title is required")
    normalize_status(ticket.status)
    normalize_priority(ticket.priority)


def public_summary(ticket: Ticket) -> str:
    validate_ticket(ticket)
    status = normalize_status(ticket.status)
    priority = normalize_priority(ticket.priority)
    title = ticket.public_title.strip()
    return f"{ticket.ticket_id.strip()} | {priority} | {status} | {title}"


def build_public_report(tickets: list[Ticket]) -> list[str]:
    for ticket in tickets:
        validate_ticket(ticket)

    ordered = sorted(
        tickets,
        key=lambda item: (
            PRIORITY_WEIGHT[normalize_priority(item.priority)],
            item.ticket_id.strip(),
        ),
    )
    return [public_summary(ticket) for ticket in ordered]


def demo_tickets() -> list[Ticket]:
    return [
        Ticket("T-300", " In Progress ", "High", "Checkout cannot finish", "Card token visible"),
        Ticket("T-301", "new", "urgent", "Login page error"),
        Ticket("T-302", "resolved", "low", "Typo in help text"),
    ]


def run_demo() -> int:
    for line in build_public_report(demo_tickets()):
        print(line)
    return 0


def test_regression_blank_status_is_rejected() -> None:
    import pytest

    ticket = Ticket("T-400", "   ", "normal", "Blank status bug")

    with pytest.raises(ValueError, match="status is required"):
        public_summary(ticket)


def test_regression_status_spacing_and_case_are_normalized() -> None:
    ticket = Ticket("T-401", " In Progress ", "normal", "Spacing bug")

    assert public_summary(ticket) == "T-401 | normal | in-progress | Spacing bug"


def test_regression_private_note_never_appears_in_public_report() -> None:
    ticket = Ticket("T-402", "new", "urgent", "Public title", "secret customer detail")

    report = build_public_report([ticket])

    assert report == ["T-402 | urgent | new | Public title"]
    assert "secret customer detail" not in "\n".join(report)


def test_regression_priority_sorting_is_stable_and_normalized() -> None:
    tickets = [
        Ticket("T-404", "new", "LOW", "Low priority"),
        Ticket("T-403", "new", " urgent ", "Urgent priority"),
        Ticket("T-405", "new", "normal", "Normal priority"),
    ]

    assert build_public_report(tickets) == [
        "T-403 | urgent | new | Urgent priority",
        "T-405 | normal | new | Normal priority",
        "T-404 | low | new | Low priority",
    ]


def test_regression_empty_report_is_allowed() -> None:
    assert build_public_report([]) == []


def test_regression_missing_public_title_is_rejected() -> None:
    import pytest

    ticket = Ticket("T-406", "new", "normal", "   ")

    with pytest.raises(ValueError, match="public_title"):
        public_summary(ticket)


def run_tests() -> int:
    import pytest

    return pytest.main([__file__])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Regression suite capstone")
    parser.add_argument("--test", action="store_true", help="run capstone tests")
    args = parser.parse_args(argv)
    if args.test:
        return run_tests()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
```

The demo prints a public report. The tests protect the bug history. In a real project, each regression test would be linked to an issue, pull request, or incident note.

## ⚠️ Common Mistakes

- Writing a regression suite that only checks the happy path.
- Including private notes in expected public output.
- Making report ordering depend on input order when reviewers need stable output.
- Forgetting empty input because it does not feel like a bug.
- Treating `--test` as a replacement for normal project test commands.

## 💡 Reminder

Every regression test should be able to answer: "What bug would come back if this test disappeared?"

## 🧼 Clean-Code Lens

- Keep validation separate from report formatting.
- Normalize status and priority in one place.
- Sort output deterministically for repeatable tests.
- Use fictional local data only.
- Keep test mode explicit with `--test`.
- Never include private notes in public report strings.

## 🧪 Practice Tasks

1. Add a regression test for an unknown priority.
2. Add a `blocked` ticket and decide where it should appear in the report.
3. Add a comment above one regression test explaining the old failure it protects.
4. Change the sort order intentionally and watch which test catches it.
5. Write a short pull-request summary describing the regression suite.

## ✅ Knowledge Check

1. Which capstone test protects privacy?
2. Why does the report sort tickets before formatting them?
3. Why is blank status rejected before report output is built?
4. What makes this suite a regression suite rather than only a demo?
5. Why does the capstone keep tests behind `--test`?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: private_note, public report, not in output
END

CHECK 2
BEGIN
  KEYWORDS: deterministic output, stable review, CI repeatability
END

CHECK 3
BEGIN
  KEYWORDS: invalid state, clear error, no misleading report
END

CHECK 4
BEGIN
  KEYWORDS: past bug behavior, explicit test names, future protection
END

CHECK 5
BEGIN
  KEYWORDS: default demo, explicit verification, automation-safe
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: unittest command-line interface](https://docs.python.org/3.14/library/unittest.html#command-line-interface)
- [Official pytest documentation: how to invoke pytest](https://docs.pytest.org/en/stable/how-to/usage.html)

## 🧭 Takeaways

- Regression suites preserve the lessons learned from past failures.
- Privacy, validation, ordering, and empty input are worth direct tests.
- Deterministic output makes debugging and review easier.
- A capstone can be realistic without touching real systems or real data.
