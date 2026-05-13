from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable


Clock = Callable[[], float]


@dataclass(frozen=True)
class TurnRecord:
    guess: int
    feedback: str


@dataclass(frozen=True)
class ReplaySummary:
    turns: tuple[TurnRecord, ...]
    won: bool
    elapsed_seconds: float


def real_clock() -> float:
    return time.perf_counter()


def build_replay_summary(
    turns: list[TurnRecord],
    won: bool,
    started_at: float,
    finished_at: float,
) -> ReplaySummary:
    elapsed = max(0.0, finished_at - started_at)
    return ReplaySummary(turns=tuple(turns), won=won, elapsed_seconds=round(elapsed, 2))


def render_replay(summary: ReplaySummary) -> str:
    result = "won" if summary.won else "lost"
    lines = [f"Session result: {result}", f"Elapsed seconds: {summary.elapsed_seconds:.2f}", "Turns:"]
    for index, turn in enumerate(summary.turns, start=1):
        lines.append(f"{index}. guess={turn.guess} feedback={turn.feedback}")
    return "\n".join(lines)


def demo_session(clock: Clock) -> ReplaySummary:
    started_at = clock()
    turns = [
        TurnRecord(guess=3, feedback="Too low."),
        TurnRecord(guess=7, feedback="Correct."),
    ]
    finished_at = clock()
    return build_replay_summary(turns, won=True, started_at=started_at, finished_at=finished_at)


if __name__ == "__main__":
    fake_times = iter([10.0, 14.25])

    def fake_clock() -> float:
        return next(fake_times)

    print(render_replay(demo_session(fake_clock)))
