# Designing Callable Main Functions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write a `main(argv)` function that can be called by tests and entry points.
- Return integer exit codes instead of calling `exit()` deep inside business logic.
- Separate parsing, validation, work, and output.
- Avoid import-time side effects that break package users.

## 🧠 Layman Explanation

A good CLI has a receptionist. The receptionist receives the user's request, checks that it makes sense, sends the work to the right person, and reports the result. The receptionist should not do every job personally.

> Key mental model: `main()` coordinates the command; small helper functions do the real work.

An installable entry point usually calls one function with no arguments. Inside that function, your code can call a testable `run(argv)` function that accepts a list of arguments. This makes the same command easy to run from a terminal and easy to test from Python.

## 🌍 Why This Matters

Professional packaging is easier when CLI modules are safe to import. Test runners, documentation tools, build tools, and entry-point wrappers may import your package. If importing the module immediately reads files, prompts users, or writes reports, the package becomes surprising and fragile.

Returning process-style exit codes also helps automation. CI jobs, scheduled tasks, and wrapper scripts can distinguish success from validation errors.

## 📚 Concept Walkthrough

| Layer | Responsibility | Should It Print? | Should It Be Tested? |
|---|---|---:|---:|
| Business function | Transform validated data | No | Yes |
| Parser function | Define arguments | No | Sometimes |
| `run(argv)` | Coordinate parse, validation, output | Yes | Yes |
| `main()` | Bridge to installed entry point | Rarely | Lightly |

## 💻 Code Example

This example formats fictional support-ticket counts. It accepts arguments through `run(argv)` so tests can call it without depending on the user's shell.

```python
from __future__ import annotations

import argparse
import sys
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    team: str
    priority: str


SAMPLE_TICKETS = (
    Ticket("billing", "high"),
    Ticket("billing", "normal"),
    Ticket("platform", "high"),
    Ticket("platform", "high"),
    Ticket("support", "normal"),
)


def summarize_by_team(tickets: tuple[Ticket, ...], *, minimum: int) -> list[str]:
    if minimum < 1:
        raise ValueError("minimum must be at least 1")
    counts = Counter(ticket.team for ticket in tickets)
    return [f"{team}: {count}" for team, count in sorted(counts.items()) if count >= minimum]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ticket-summary",
        description="Summarize fictional support tickets by team.",
        suggest_on_error=True,
        color=False,
    )
    parser.add_argument("--minimum", type=int, default=1, help="Smallest team count to show.")
    return parser


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        rows = summarize_by_team(SAMPLE_TICKETS, minimum=args.minimum)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    if not rows:
        print("No teams matched the selected minimum.")
        return 0

    for row in rows:
        print(row)
    return 0


def main() -> int:
    return run()


if __name__ == "__main__":
    raise SystemExit(main())
```

## ⚠️ Common Mistakes

- Calling `parse_args()` at import time instead of inside `run()` or `main()`.
- Mixing business rules with printing so the logic is hard to test.
- Returning strings from `main()` and expecting the shell to understand them.
- Calling `sys.exit()` inside helper functions that tests need to exercise.
- Hiding validation failures behind a success exit code.

## 💡 Reminder

Entry-point callables should be boring. They should coordinate work and return a clear integer result.

## 🧼 Clean-Code Lens

- Put pure transformations in functions that accept normal Python values.
- Keep `argparse` setup in a dedicated builder function.
- Convert validation failures into user-friendly CLI messages at the edge.
- Use `raise SystemExit(main())` only in the `if __name__ == "__main__"` block.

## 🧪 Practice Tasks

1. Add a `--priority` option that filters the sample tickets before counting.
2. Write a pure helper that returns the `Counter` without printing.
3. Change validation so `--minimum 0` returns exit code `2`.
4. Sketch how `[project.scripts]` would point to this module's `main()`.

## ✅ Knowledge Check

1. Why is `run(argv)` easier to test than code that reads only `sys.argv`?
2. Which function should contain the core ticket-counting logic?
3. Why should helper functions avoid calling `sys.exit()`?
4. What does exit code `0` usually mean?
5. Why is import-time parsing dangerous in packaged projects?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  ADD: optional argument
  FILTER: tickets before summarize
  VALIDATE: known priorities
END

TASK 2
BEGIN
  INPUT: ticket tuple
  RETURN: Counter
  AVOID: print
END

TASK 3
BEGIN
  CHECK: minimum less than 1
  REPORT: stderr message
  RETURN: 2
END

TASK 4
BEGIN
  MAP: ticket-summary = package.cli:main
  NOTE: callable returns integer
END
```

## 🔗 Resources

- [Official Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 `sys` documentation](https://docs.python.org/3.14/library/sys.html)
- [Python Packaging User Guide: Creating executable scripts](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/#creating-executable-scripts)

## 🧭 Takeaways

- A CLI entry point should call a small, import-safe function.
- `run(argv)` keeps command behavior testable.
- Business logic should not depend on terminal state.
- Process exit codes help automation understand success and failure.

