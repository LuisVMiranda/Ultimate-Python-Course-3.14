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