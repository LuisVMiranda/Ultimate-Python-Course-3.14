# Timing, Replay, and Terminal Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why timing belongs at the edge of a terminal game.
- Use an injectable clock for testable elapsed-time behavior.
- Build replay summaries without storing private player information.
- Keep terminal printing separate from the data that describes a session.

## 🧠 Layman Explanation

Timing tells the game how long something took. A terminal game might show that the player solved a challenge in 18 seconds.

But tests should not wait 18 real seconds. A test can use a fake clock that returns planned times. The game logic learns about elapsed time without depending on the real wall clock.

> Key mental model: real time is useful for players, but fake time is useful for tests.

## 🌍 Why This Matters

Timing matters in games because it affects challenge, pacing, animation, cooldowns, and performance. Even a number game can teach the boundary: collect time at the outside, pass simple values into logic, and keep replay data minimal.

| Concern | Beginner Habit |
|---|---|
| Elapsed time | Use `time.perf_counter()` near the terminal loop |
| Tests | Inject a fake clock |
| Replay | Store guesses and feedback, not personal data |
| Performance | Avoid sleeping inside rule functions |
| Privacy | Do not ask for names or save identifiers yet |

This month does not introduce save files. If learners later save replays, they must validate paths, minimize data, and document what is stored.

## 📚 Concept Walkthrough

A clock can be any function that returns a number. The production clock calls `time.perf_counter`. The test clock returns fixed values.

| Clock Type | Example Use |
|---|---|
| Real clock | Show elapsed play time during a real session |
| Fake clock | Test that elapsed time is calculated correctly |
| Replay summary | Show turns, final result, and duration |
| Renderer | Convert summary data into terminal text |

The important habit is not the exact timer. The habit is keeping timing and printing away from core rules.

## 💻 Code Example

```python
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
```

The replay stores guesses and feedback, not player names or device information. That keeps the example privacy-minimized while still useful for debugging and learning.

## ⚠️ Common Mistakes

- Calling `time.sleep()` inside rule functions to fake pacing.
- Making tests depend on real elapsed seconds.
- Saving player names or machine details when the game does not need them.
- Mixing replay data creation with terminal formatting.
- Letting negative elapsed time appear when a fake clock is configured incorrectly.

## 💡 Reminder

Time should be an input to logic, not a hidden dependency buried inside every function.

## 🧼 Clean-Code Lens

- Use `time.perf_counter()` for elapsed durations, not calendar time.
- Inject a clock when code must be tested.
- Round display values at the presentation boundary.
- Keep replay records small and purpose-limited.
- Avoid blocking waits in core update logic.

## 🧪 Practice Tasks

1. Add a `turn_count` property to the replay summary renderer.
2. Write a fake clock that simulates a 30-second session.
3. Add one losing replay example.
4. Explain why replay records should avoid player names in this beginner project.
5. Identify where a real terminal loop would call `real_clock()`.

## ✅ Knowledge Check

1. Why is `time.perf_counter()` useful for elapsed game time?
2. Why should tests use a fake clock?
3. What information does `ReplaySummary` intentionally avoid storing?
4. Which function converts replay data into terminal text?
5. Why should timing not be hidden inside scoring rules?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: duration, monotonic-style measurement, session timing
END

CHECK 2
BEGIN
  CONSIDER: deterministic tests, no real waiting, controlled values
END

CHECK 3
BEGIN
  WATCH: names, device details, unnecessary identifiers
END

CHECK 4
BEGIN
  LOOK AT: render_replay
END

CHECK 5
BEGIN
  CONSIDER: separation, testability, no hidden dependency
END
```

## 🔗 Resources

- [Official Python 3.14 time documentation](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 typing documentation](https://docs.python.org/3.14/library/typing.html)
- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Timing is a boundary concern that should stay easy to replace in tests.
- Replay summaries are useful when they are small, clear, and privacy-minimized.
- Terminal rendering should format data without owning the game rules.
