# 06 - Complexity Comparison Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local complexity comparison reporter.
- Compare list scans, set membership, and sorted threshold lookup.
- Separate algorithmic reasoning from observed timing.
- Run deterministic tests with an explicit test mode.

## 🧠 Layman Explanation

This capstone is a small performance lab notebook. You will create fictional support-ticket data, run a few safe comparisons, and write a report that explains what the observations mean.

The goal is not to crown one magic tool. The goal is to practice professional performance thinking: state the question, choose evidence, respect limits, and avoid overclaiming.

> Mental model: a useful performance report explains the workload, the tradeoff, the evidence, and the limits.

## 🌍 Why This Matters

Performance problems are often communication problems before they are code problems. A teammate asks, "Why is this slow?" A manager asks, "Will it survive more data?" A reviewer asks, "Why did you choose a set here?"

This capstone gives you a pattern for answering those questions with calm, local evidence.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility | Professional Habit |
|---|---|---|
| `Ticket` | Fictional local data | Avoid private data in examples |
| `build_ticket_ids()` | Controlled input sizes | Make experiments repeatable |
| `compare_membership()` | List vs set membership | Match collection to operation |
| `classify_age()` | Sorted threshold lookup | Validate assumptions |
| `build_report()` | Notebook-style explanation | Separate evidence from claims |
| `--test` mode | Deterministic checks | Keep validation explicit |

## 💻 Complete Capstone

Save this as `complexity_comparison_capstone.py`. Run the demo with `python complexity_comparison_capstone.py`. Run tests with `python complexity_comparison_capstone.py --test`.

```python
from __future__ import annotations

import argparse
import timeit
from bisect import bisect_right
from dataclasses import dataclass


@dataclass(frozen=True)
class TimingRow:
    size: int
    list_seconds: float
    set_seconds: float


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    age_hours: int


AGE_LIMITS = (8, 24, 72, 168)
AGE_LABELS = ("same-day", "next-day", "standard", "stale", "expired")


def build_ticket_ids(size: int) -> list[str]:
    if size <= 0:
        raise ValueError("size must be positive")
    return [f"TICKET-{number:06d}" for number in range(size)]


def list_contains(ticket_ids: list[str], target: str) -> bool:
    return target in ticket_ids


def set_contains(ticket_lookup: set[str], target: str) -> bool:
    return target in ticket_lookup


def best_time(callable_under_test, number: int = 500) -> float:
    if number <= 0:
        raise ValueError("number must be positive")
    return min(timeit.repeat(callable_under_test, number=number, repeat=5))


def compare_membership(sizes: tuple[int, ...]) -> list[TimingRow]:
    rows: list[TimingRow] = []
    for size in sizes:
        ticket_ids = build_ticket_ids(size)
        ticket_lookup = set(ticket_ids)
        missing = "TICKET-MISSING"
        rows.append(
            TimingRow(
                size=size,
                list_seconds=best_time(lambda: list_contains(ticket_ids, missing)),
                set_seconds=best_time(lambda: set_contains(ticket_lookup, missing)),
            )
        )
    return rows


def classify_age(age_hours: int) -> str:
    if age_hours < 0:
        raise ValueError("age_hours must not be negative")
    index = bisect_right(AGE_LIMITS, age_hours)
    return AGE_LABELS[index]


def build_report(rows: list[TimingRow]) -> str:
    if not rows:
        raise ValueError("at least one timing row is required")
    lines = [
        "Complexity Comparison Report",
        "============================",
        "Workload: fictional support-ticket IDs; missing ID membership checks.",
        "Reasoning: list membership may scan; set membership uses a lookup structure.",
        "",
        "| Size | List seconds | Set seconds |",
        "|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(f"| {row.size} | {row.list_seconds:.6f} | {row.set_seconds:.6f} |")
    lines.extend(
        [
            "",
            "Boundary check: a ticket aged 24 hours is classified as "
            f"{classify_age(24)!r}.",
            "Limit: timing values are local observations, not universal guarantees.",
            "Decision note: build a set when repeated membership checks dominate the workload.",
        ]
    )
    return "\n".join(lines)


def run_demo() -> int:
    rows = compare_membership((100, 1_000, 5_000))
    print(build_report(rows))
    return 0


def test_build_ticket_ids_rejects_bad_size() -> None:
    try:
        build_ticket_ids(0)
    except ValueError as exc:
        assert "positive" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_membership_helpers_agree() -> None:
    ticket_ids = build_ticket_ids(5)
    ticket_lookup = set(ticket_ids)
    assert list_contains(ticket_ids, "TICKET-000003") is True
    assert set_contains(ticket_lookup, "TICKET-000003") is True
    assert list_contains(ticket_ids, "TICKET-MISSING") is False
    assert set_contains(ticket_lookup, "TICKET-MISSING") is False


def test_classify_age_boundaries() -> None:
    assert classify_age(0) == "same-day"
    assert classify_age(8) == "next-day"
    assert classify_age(24) == "standard"
    assert classify_age(200) == "expired"


def test_build_report_requires_rows() -> None:
    try:
        build_report([])
    except ValueError as exc:
        assert "timing row" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_build_report_includes_limits() -> None:
    rows = [TimingRow(size=10, list_seconds=0.001, set_seconds=0.0001)]
    report = build_report(rows)
    assert "local observations" in report
    assert "Decision note" in report


def run_tests() -> int:
    test_build_ticket_ids_rejects_bad_size()
    test_membership_helpers_agree()
    test_classify_age_boundaries()
    test_build_report_requires_rows()
    test_build_report_includes_limits()
    print("5 tests passed")
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a local complexity comparison report.")
    parser.add_argument("--test", action="store_true", help="run deterministic capstone tests")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.test:
        return run_tests()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Treating one timing table as proof | Results vary by machine and workload | State limits clearly |
| Forgetting setup cost | A set must be built before it helps | Explain repeated-check context |
| Mixing real production data into examples | Privacy and compliance risk | Use fictional local fixtures |
| Skipping boundary tests | Classification bugs hide at edges | Test exact thresholds |

## 💡 Reminder

A good performance note is honest about what it measured and what it did not measure.

## 🧼 Clean-Code Lens

- Use dataclasses for structured timing rows.
- Keep demo behavior and test behavior separate.
- Validate sizes and report inputs.
- Keep timing sizes bounded for a learner machine.
- Make conclusions modest and evidence-based.

## 🧪 Practice Tasks

1. Add a size of `10_000` to the demo and rerun the report.
2. Add a test for `classify_age(-1)`.
3. Add a report line explaining the cost of building `set(ticket_ids)`.
4. Write a pull-request comment recommending either a list or a set for repeated checks.

## ✅ Knowledge Check

1. What question does this capstone answer?
2. Why does the report mention fictional data?
3. Why does `classify_age()` test exact boundaries?
4. Why does the decision note mention repeated membership checks?
5. Why should timing results be described as local observations?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: bounded size, negative age, setup cost, repeated lookup context
  WATCH: report evidence should stay honest and privacy-safe
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: list vs set membership, privacy, threshold edge, setup tradeoff, environment variability
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: `timeit`](https://docs.python.org/3.14/library/timeit.html)
- [Python 3.14 Standard Library: `bisect`](https://docs.python.org/3.14/library/bisect.html)
- [Python 3.14 Standard Library: Built-in Types](https://docs.python.org/3.14/library/stdtypes.html)

## 🧭 Takeaways

- The capstone compares approaches through both reasoning and timing.
- List scans and set lookups serve different tradeoffs.
- Sorted thresholds require clear boundary tests.
- Performance claims should include assumptions and limits.
- Professional reports separate observations from universal claims.

