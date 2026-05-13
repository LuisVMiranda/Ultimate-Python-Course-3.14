# Testing Grid Rules and Blocked Moves

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test movement rules without interactive input.
- Verify blocked moves, valid moves, and winning moves.
- Use small fixtures for readable grid tests.
- Write failure messages that help debug puzzle rules.

## 🧠 Layman Explanation

A grid puzzle test is like replaying a short move list and checking the result. If the player walks into a wall, the test checks that the player stayed put. If the player moves east onto floor, the test checks that the column changed. If the player reaches the goal, the test checks that the game marks a win.

Tests are not separate from game development. They are how you prove the rules still work after the level grows.

> Key mental model: test the rules by replaying commands, not by typing into the terminal.

## 🌍 Why This Matters

Game projects invite small regressions. A new wall tile can break an old path. A command alias can bypass validation. A win condition can trigger too early.

| Test Type | What It Protects | Example |
|---|---|---|
| Valid movement | Controls feel reliable | East moves one column |
| Wall collision | Level boundaries matter | North into `#` stays put |
| Edge collision | Map indexing stays safe | West outside map is blocked |
| Goal condition | Win rules are honest | Standing on `G` wins |
| Invalid command | Input stays predictable | `dance` does not move |

Testing also supports portfolio work. A small game with clear tests often looks more professional than a larger game with no proof of behavior.

## 📚 Concept Walkthrough

The easiest tests call update functions directly. Avoid testing through `input()`. Interactive input belongs in a thin shell around the engine.

| Function Role | Test Strategy |
|---|---|
| Parser | Give text, expect command or rejection |
| Movement | Give state and direction, expect new state |
| Collision | Give target point, expect moved or blocked |
| Renderer | Give state, expect important text |

Use tiny level fixtures. A test level should be just large enough to express the rule.

## 💻 Code Example

```python
from __future__ import annotations

import unittest
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Point:
    row: int
    column: int


@dataclass(frozen=True)
class Level:
    tiles: tuple[str, ...]
    goal: Point


@dataclass(frozen=True)
class GameState:
    player: Point
    message: str = "Ready."
    won: bool = False


DIRECTIONS: dict[str, Point] = {
    "north": Point(-1, 0),
    "south": Point(1, 0),
    "west": Point(0, -1),
    "east": Point(0, 1),
}


def tile_at(level: Level, point: Point) -> str | None:
    if point.row < 0 or point.row >= len(level.tiles):
        return None
    if point.column < 0 or point.column >= len(level.tiles[0]):
        return None
    return level.tiles[point.row][point.column]


def add_points(left: Point, right: Point) -> Point:
    return Point(left.row + right.row, left.column + right.column)


def step(level: Level, state: GameState, direction: str) -> GameState:
    if direction not in DIRECTIONS:
        return replace(state, message="Unknown direction.")

    target = add_points(state.player, DIRECTIONS[direction])
    tile = tile_at(level, target)
    if tile is None or tile == "#":
        return replace(state, message="Blocked.")
    return GameState(player=target, message="Moved.", won=target == level.goal)


class GridRuleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.level = Level(
            tiles=(
                "#####",
                "#...#",
                "#.G.#",
                "#####",
            ),
            goal=Point(2, 2),
        )

    def test_valid_move_changes_position(self) -> None:
        state = step(self.level, GameState(Point(1, 1)), "east")
        self.assertEqual(state.player, Point(1, 2))
        self.assertFalse(state.won)

    def test_wall_blocks_movement(self) -> None:
        start = GameState(Point(1, 1))
        state = step(self.level, start, "north")
        self.assertEqual(state.player, start.player)
        self.assertIn("Blocked", state.message)

    def test_goal_marks_win(self) -> None:
        state = step(self.level, GameState(Point(2, 1)), "east")
        self.assertEqual(state.player, Point(2, 2))
        self.assertTrue(state.won)

    def test_unknown_direction_does_not_move(self) -> None:
        start = GameState(Point(1, 1))
        state = step(self.level, start, "jump")
        self.assertEqual(state.player, start.player)
        self.assertFalse(state.won)


if __name__ == "__main__":
    unittest.main()
```

The tests use direct function calls. No keyboard input, sleep timers, random choices, or screen clearing are needed.

## ⚠️ Common Mistakes

- Testing only the happy path.
- Using a huge level fixture that hides the rule under test.
- Depending on interactive `input()` in automated tests.
- Checking only messages and forgetting player position.
- Letting invalid commands change state.

## 💡 Reminder

Every movement feature should have at least one test for allowed behavior and one test for blocked behavior.

## 🧼 Clean-Code Lens

- Keep test levels tiny and readable.
- Use direct state updates instead of terminal input.
- Assert state changes, not just printed text.
- Include blocked movement and invalid command cases.
- Give tests names that describe the rule being protected.

## 🧪 Practice Tasks

1. Add a test for moving south into a wall.
2. Add a test for moving west from column `0` in a custom level.
3. Add a `moves` count and test that blocked moves do not increase it.
4. Write a test name that clearly describes a bug you want to prevent.
5. Explain why a tiny fixture can be better than a full-size level in unit tests.

## ✅ Knowledge Check

1. Why should grid rule tests avoid interactive `input()`?
2. What does `test_wall_blocks_movement()` prove?
3. Why should tests check player position after a blocked move?
4. What does the goal test check besides the new position?
5. Why are invalid-command tests important for terminal games?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: automation, repeatability, direct update functions
END

CHECK 2
BEGIN
  LOOK AT: same player position, blocked message
END

CHECK 3
BEGIN
  WATCH: accidental movement, hidden collision bug
END

CHECK 4
BEGIN
  LOOK AT: won flag, target equals goal
END

CHECK 5
BEGIN
  CONSIDER: validation, predictable state, no accidental commands
END
```

## 🔗 Resources

- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 tutorial: errors and exceptions](https://docs.python.org/3.14/tutorial/errors.html)

## 🧭 Takeaways

- Grid tests should replay rules directly instead of typing through the terminal.
- Blocked moves deserve tests as much as successful moves.
- Small fixtures make movement bugs easier to see and fix.
