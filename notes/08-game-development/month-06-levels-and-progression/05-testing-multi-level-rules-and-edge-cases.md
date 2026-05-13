# Testing Multi-Level Rules and Edge Cases

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Identify the highest-risk rules in a multi-level game.
- Use `unittest` to test several levels with `subTest()`.
- Test blocked movement, locked exits, and final-level completion.
- Keep graphical loops thin by testing rule functions directly.

## 🧠 Layman Explanation

Testing a multi-level game is like checking a board game rulebook. You do not need to play a full tournament to verify every rule. You can set up small situations: player hits a wall, player reaches the exit early, player completes the final level.

These small tests catch the problems that players notice immediately. They also keep the interactive loop smaller because the complicated decisions already have tests.

> Key mental model: test tiny game situations, not only full play sessions.

## 🌍 Why This Matters

Multi-level bugs can feel unfair. A player might collect every coin but stay locked out. A level might advance twice. A wall might block from one side but not another. Focused tests make these issues visible before the game feels broken.

| Rule Area | Edge Case To Test |
|---|---|
| Level parsing | Missing player, missing exit, uneven rows |
| Movement | Wall collision, boundary clamp, diagonal commands |
| Goals | Exit locked until objective complete |
| Progression | Next level unlocks once |
| Final victory | No missing next-level lookup |

## 📚 Concept Walkthrough

Good tests for game rules usually set up a small world and one action. You do not need art, sound, or a display window. You need:

1. A known level.
2. A known player state.
3. One command or event.
4. A precise expected result.

`unittest.subTest()` is useful when the same rule should hold across several level definitions.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
import unittest


Position = tuple[int, int]


class Outcome(Enum):
    MOVED = auto()
    BLOCKED = auto()
    EXIT_LOCKED = auto()
    LEVEL_COMPLETE = auto()


@dataclass(frozen=True)
class TinyLevel:
    level_id: str
    start: Position
    exit: Position
    walls: frozenset[Position]
    coins: frozenset[Position]


@dataclass(frozen=True)
class TinyState:
    position: Position
    coins_left: frozenset[Position]


LEVELS = (
    TinyLevel("one", (1, 1), (1, 3), frozenset({(0, 1), (2, 1)}), frozenset({(1, 2)})),
    TinyLevel("two", (2, 1), (2, 3), frozenset({(1, 1), (3, 1)}), frozenset({(2, 2)})),
)


def move(position: Position, command: str) -> Position:
    row, column = position
    deltas = {
        "up": (-1, 0),
        "down": (1, 0),
        "left": (0, -1),
        "right": (0, 1),
    }
    row_delta, column_delta = deltas.get(command, (0, 0))
    return (row + row_delta, column + column_delta)


def apply_command(level: TinyLevel, state: TinyState, command: str) -> tuple[TinyState, Outcome]:
    candidate = move(state.position, command)
    if candidate in level.walls:
        return state, Outcome.BLOCKED

    coins_left = state.coins_left - {candidate}
    updated = TinyState(candidate, coins_left)

    if candidate == level.exit:
        if coins_left:
            return updated, Outcome.EXIT_LOCKED
        return updated, Outcome.LEVEL_COMPLETE
    return updated, Outcome.MOVED


class MultiLevelRuleTests(unittest.TestCase):
    def test_wall_blocks_on_multiple_levels(self) -> None:
        for level in LEVELS:
            with self.subTest(level=level.level_id):
                state = TinyState(level.start, level.coins)
                updated, outcome = apply_command(level, state, "up")
                self.assertEqual(updated.position, level.start)
                self.assertIs(outcome, Outcome.BLOCKED)

    def test_coin_is_removed_when_player_moves_onto_it(self) -> None:
        level = LEVELS[0]
        state = TinyState(level.start, level.coins)
        updated, outcome = apply_command(level, state, "right")
        self.assertIs(outcome, Outcome.MOVED)
        self.assertEqual(updated.coins_left, frozenset())

    def test_exit_is_locked_when_coins_remain(self) -> None:
        level = LEVELS[0]
        state = TinyState((1, 2), level.coins)
        updated, outcome = apply_command(level, state, "right")
        self.assertEqual(updated.position, level.exit)
        self.assertIs(outcome, Outcome.EXIT_LOCKED)

    def test_exit_completes_level_after_coin_is_collected(self) -> None:
        level = LEVELS[0]
        state = TinyState((1, 2), frozenset())
        updated, outcome = apply_command(level, state, "right")
        self.assertEqual(updated.position, level.exit)
        self.assertIs(outcome, Outcome.LEVEL_COMPLETE)


if __name__ == "__main__":
    unittest.main()
```

This test file is small, but it covers the rules that would create the most obvious player frustration.

## ⚠️ Common Mistakes

- Testing only the first level and assuming later levels behave the same.
- Testing full game loops when a pure rule function would be clearer.
- Forgetting to test locked exits.
- Letting tests open an interactive window by default.
- Writing tests that depend on random timing or frame rate.

## 💡 Reminder

One strong test sets up one clear situation and checks one important behavior.

## 🧼 Clean-Code Lens

- Use `subTest()` when the same behavior should hold across multiple levels.
- Keep test data tiny and readable.
- Use enum outcomes instead of checking vague strings.
- Keep rendering, sound, and event polling outside rule tests.
- Test edge cases as first-class behavior, not afterthoughts.

## 🧪 Practice Tasks

1. Add a third level to `LEVELS` and make the wall test cover it automatically.
2. Add a boundary rule that blocks movement outside row `0..3` and column `0..4`.
3. Write a test for an unknown command such as `"dance"`.
4. Add a two-coin level and verify the exit stays locked after one coin.
5. Explain which rule tests should run in CI before a game release.

## ✅ Knowledge Check

1. Why is `subTest()` useful for multi-level games?
2. Which rule prevents the player from finishing too early?
3. Why should tests avoid the interactive loop by default?
4. What makes a tiny test level useful?
5. Which edge case would you test before adding more art?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  USE: same assertion, many level IDs, clearer failures
END

CHECK 2
BEGIN
  LOOK AT: coins_left, exit, EXIT_LOCKED
END

CHECK 3
BEGIN
  CONSIDER: automation, speed, deterministic behavior
END

CHECK 4
BEGIN
  INCLUDE: known start, known walls, known coins, one command
END

CHECK 5
BEGIN
  PRIORITIZE: parsing, blocked moves, locked exits, final victory
END
```

## 🔗 Resources

- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 enum documentation](https://docs.python.org/3.14/library/enum.html)
- [pygame-ce Rect documentation](https://pyga.me/docs/ref/rect.html)
- [pygame-ce event documentation](https://pyga.me/docs/ref/event.html)

## 🧭 Takeaways

- Multi-level games need tests for more than the first level.
- Rule tests should be small, deterministic, and window-free.
- Locked exits, blocked movement, and final victory are high-value edge cases.
