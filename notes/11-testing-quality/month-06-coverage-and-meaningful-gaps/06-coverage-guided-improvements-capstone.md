# Coverage-Guided Improvements Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small tested utility with realistic support-workflow rules.
- Use coverage gaps to choose better tests.
- Add tests for validation, boundary, and privacy-sensitive behavior.
- Run a deterministic capstone test suite from the command line.

## 🧠 Layman Explanation

This capstone starts with a support-ticket triage utility. The tests prove the obvious path first. Then you use the coverage mindset from this month to ask what important behavior is still untested.

The goal is not to worship a number. The goal is to improve trust in the code by testing the gaps that matter.

> Key mental model: coverage points to silence; your job is to decide which silence is risky.

## 🌍 Why This Matters

QA automation, backend, DevOps, and support engineering teams often improve existing suites instead of starting from scratch. You inherit tests, run a report, find suspicious gaps, and add the smallest useful tests that protect behavior.

This workflow is a job-ready habit: inspect, prioritize, test, rerun, and explain what changed.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility | Coverage-Guided Question |
|---|---|---|
| `Ticket` | Local fictional input record | Are invalid values rejected? |
| `score_ticket()` | Business priority logic | Are all decision outcomes tested? |
| `redact_summary()` | Privacy-safe display | Is sensitive text protected? |
| `build_triage_report()` | Public report shape | Are empty and mixed lists tested? |
| `--test` mode | Deterministic verification | Can tests run without external services? |

All examples use fictional data. The code does not call a network, read secrets, mutate user folders, or depend on real support tickets.

## 💻 Complete Capstone

Save this as `coverage_guided_triage_capstone.py`. Run the demo with `python coverage_guided_triage_capstone.py`. Run tests with `python coverage_guided_triage_capstone.py --test`.

```python
from __future__ import annotations

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    minutes_waiting: int
    tier: str
    summary: str
    has_private_data: bool = False


def score_ticket(ticket: Ticket) -> str:
    if not ticket.ticket_id:
        raise ValueError("ticket_id is required")
    if ticket.minutes_waiting < 0:
        raise ValueError("minutes_waiting cannot be negative")
    if ticket.has_private_data:
        return "privacy-review"
    if ticket.tier == "enterprise" and ticket.minutes_waiting >= 30:
        return "urgent"
    if ticket.minutes_waiting >= 120:
        return "aged"
    return "normal"


def redact_summary(ticket: Ticket) -> str:
    summary = ticket.summary.strip()
    if not summary:
        return "(no summary)"
    if ticket.has_private_data:
        return "[redacted private summary]"
    return summary


def build_triage_report(tickets: list[Ticket]) -> list[str]:
    report: list[str] = []
    for ticket in tickets:
        lane = score_ticket(ticket)
        safe_summary = redact_summary(ticket)
        report.append(f"{ticket.ticket_id} | {lane} | {safe_summary}")
    return report


def demo_tickets() -> list[Ticket]:
    return [
        Ticket("T-100", 45, "enterprise", "Checkout outage"),
        Ticket("T-101", 10, "standard", "Account email visible", True),
        Ticket("T-102", 150, "standard", "Waiting on callback"),
    ]


def run_demo() -> int:
    for line in build_triage_report(demo_tickets()):
        print(line)
    return 0


def test_report_includes_lanes_and_safe_summaries() -> None:
    tickets = [
        Ticket("T-1", 45, "enterprise", "Checkout outage"),
        Ticket("T-2", 10, "standard", "Customer phone included", True),
    ]

    report = build_triage_report(tickets)

    assert report == [
        "T-1 | urgent | Checkout outage",
        "T-2 | privacy-review | [redacted private summary]",
    ]


def test_scores_aged_standard_ticket() -> None:
    ticket = Ticket("T-3", 120, "standard", "Old callback")

    assert score_ticket(ticket) == "aged"


def test_scores_normal_ticket() -> None:
    ticket = Ticket("T-4", 20, "standard", "Short wait")

    assert score_ticket(ticket) == "normal"


def test_rejects_missing_ticket_id() -> None:
    import pytest

    with pytest.raises(ValueError, match="ticket_id"):
        score_ticket(Ticket("", 10, "standard", "Missing id"))


def test_rejects_negative_wait_time() -> None:
    import pytest

    with pytest.raises(ValueError, match="negative"):
        score_ticket(Ticket("T-5", -1, "standard", "Impossible wait"))


def test_empty_summary_gets_placeholder() -> None:
    ticket = Ticket("T-6", 5, "standard", "   ")

    assert redact_summary(ticket) == "(no summary)"


def test_empty_report_is_empty_list() -> None:
    assert build_triage_report([]) == []


def run_tests() -> int:
    import pytest

    return pytest.main([__file__])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Coverage-guided triage capstone")
    parser.add_argument("--test", action="store_true", help="run capstone tests")
    args = parser.parse_args(argv)
    if args.test:
        return run_tests()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
```

After writing or extracting this file, you can run pytest normally. To inspect coverage locally, use:

```bash
python -m coverage run --branch -m pytest coverage_guided_triage_capstone.py
python -m coverage report -m
```

If a report shows missing lines, do not add tests mechanically. Ask whether the missing code protects validation, privacy, boundaries, or user-visible behavior.

## ⚠️ Common Mistakes

- Adding a test that calls the function but checks no meaningful result.
- Forgetting privacy redaction because the report path already passed.
- Testing only enterprise tickets and missing standard aged tickets.
- Ignoring empty input because it feels boring.
- Publishing coverage output with private local paths.

## 💡 Reminder

The capstone is complete when the tests explain the important behavior, not when the percentage looks impressive.

## 🧼 Clean-Code Lens

- Keep scoring, redaction, and reporting separate.
- Use fictional data for examples and tests.
- Validate impossible ticket states before producing reports.
- Test privacy behavior directly.
- Run capstone tests through `--test` so the default demo stays learner-friendly.
- Use coverage output as review input, not as a substitute for review.

## 🧪 Practice Tasks

1. Add a `vip` tier and decide whether it should outrank `aged`.
2. Add a test proving private summaries stay redacted even for enterprise tickets.
3. Add a review note explaining why `test_empty_report_is_empty_list()` matters.
4. Run coverage with branch tracking and identify any remaining low-risk gaps.
5. Write a short pull-request summary of the coverage-guided improvement.

## ✅ Knowledge Check

1. Why does the capstone separate `score_ticket()` from `build_triage_report()`?
2. Which tests protect privacy-sensitive behavior?
3. Why is an empty report worth testing?
4. What should you ask before adding a test for a missing line?
5. Why does the capstone keep `--test` separate from the default demo?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: separation of concerns, focused tests, reusable logic
END

CHECK 2
BEGIN
  KEYWORDS: private data, redacted summary, privacy-review
END

CHECK 3
BEGIN
  KEYWORDS: boundary case, no tickets, stable return type
END

CHECK 4
BEGIN
  KEYWORDS: risk, behavior, validation, privacy, user impact
END

CHECK 5
BEGIN
  KEYWORDS: learner demo, deterministic tests, explicit flag
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Coverage.py documentation: branch coverage](https://coverage.readthedocs.io/en/latest/branch.html)
- [Official pytest documentation: how to invoke pytest](https://docs.pytest.org/en/stable/how-to/usage.html)

## 🧭 Takeaways

- Coverage-guided improvement starts with risk, not vanity.
- Validation, privacy, boundaries, and empty input deserve direct tests.
- Small separated functions make missing behavior easier to test.
- A useful capstone can run locally, deterministically, and safely.
