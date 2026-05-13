# Grid Puzzle Game Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine coordinates, movement, collision, rendering, and tests.
- Build a small terminal grid puzzle with one pushable crate.
- Keep the interactive loop thin and the puzzle engine deterministic.
- Present the project as a portfolio prototype with clear scope and limits.

## 🧠 Layman Explanation

The capstone is a tiny warehouse puzzle. The player moves around walls and pushes a crate onto a goal. The rules are simple, but the architecture matters: the map knows walls and goals, the state knows where moving pieces are, the update function applies one command, and tests prove the rules.

Think of the game as a board puzzle. The board does not change shape, but pieces move on top of it.

> Key mental model: a grid puzzle is static terrain plus moving state plus tested rules.

## 🌍 Why This Matters

This capstone is a strong beginner game project because it teaches more than movement. It introduces collision between multiple objects, level validation, state transitions, feedback, tests, and scope control.

| Capstone Part | Professional Signal |
|---|---|
| Level parser | Learner validates content before play |
| Coordinate type | Learner avoids row and column confusion |
| Movement engine | Learner separates rules from input |
| Collision checks | Learner handles walls, crates, and goals safely |
| Renderer | Learner communicates state clearly |
| Tests | Learner proves winning and blocked paths |

This is not a full Sokoban engine, not a graphical game, and not a level editor. It is a local terminal prototype using built-in level data.

## 📚 Concept Walkthrough

The capstone uses these symbols:

| Symbol | Meaning |
|---|---|
| `#` | Wall |
| `.` | Floor |
| `G` | Goal |
| `P` | Player start |
| `C` | Crate start |

The parser finds the start positions, validates one player, one crate, and one goal, then stores terrain separately from moving state.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import unittest
from dataclasses import dataclass, replace


WALL = "#"
FLOOR = "."
GOAL = "G"
PLAYER = "P"
CRATE = "C"
CRATE_ON_GOAL = "*"


@dataclass(frozen=True)
class Point:
    row: int
    column: int


@dataclass(frozen=True)
class Level:
    title: str
    tiles: tuple[str, ...]
    player_start: Point
    crate_start: Point
    goal: Point


@dataclass(frozen=True)
class GameState:
    player: Point
    crate: Point
    message: str = "Move with north, south, east, west, or quit."
    moves: int = 0
    finished: bool = False
    won: bool = False


DIRECTIONS: dict[str, Point] = {
    "north": Point(-1, 0),
    "south": Point(1, 0),
    "west": Point(0, -1),
    "east": Point(0, 1),
}

ALIASES: dict[str, str] = {
    "n": "north",
    "s": "south",
    "w": "west",
    "e": "east",
}

DEFAULT_LEVEL = [
    "#######",
    "#P.CG.#",
    "#.....#",
    "#######",
]


def add_points(left: Point, right: Point) -> Point:
    return Point(left.row + right.row, left.column + right.column)


def normalize(text: str) -> str:
    return " ".join(text.strip().lower().split())


def parse_level(title: str, lines: list[str]) -> Level:
    if not lines:
        raise ValueError("Level must contain at least one row.")

    width = len(lines[0])
    player_starts: list[Point] = []
    crate_starts: list[Point] = []
    goals: list[Point] = []
    cleaned: list[str] = []

    for row_index, line in enumerate(lines):
        if len(line) != width:
            raise ValueError("Every level row must have the same width.")
        row_tiles: list[str] = []
        for column_index, tile in enumerate(line):
            point = Point(row_index, column_index)
            if tile == PLAYER:
                player_starts.append(point)
                row_tiles.append(FLOOR)
            elif tile == CRATE:
                crate_starts.append(point)
                row_tiles.append(FLOOR)
            elif tile == GOAL:
                goals.append(point)
                row_tiles.append(GOAL)
            elif tile in {WALL, FLOOR}:
                row_tiles.append(tile)
            else:
                raise ValueError(f"Unsupported tile: {tile!r}")
        cleaned.append("".join(row_tiles))

    if len(player_starts) != 1:
        raise ValueError("Level must contain exactly one player start.")
    if len(crate_starts) != 1:
        raise ValueError("Level must contain exactly one crate.")
    if len(goals) != 1:
        raise ValueError("Level must contain exactly one goal.")

    return Level(
        title=title,
        tiles=tuple(cleaned),
        player_start=player_starts[0],
        crate_start=crate_starts[0],
        goal=goals[0],
    )


def starting_state(level: Level) -> GameState:
    return GameState(player=level.player_start, crate=level.crate_start)


def tile_at(level: Level, point: Point) -> str | None:
    if point.row < 0 or point.row >= len(level.tiles):
        return None
    if point.column < 0 or point.column >= len(level.tiles[0]):
        return None
    return level.tiles[point.row][point.column]


def is_blocked_terrain(level: Level, point: Point) -> bool:
    tile = tile_at(level, point)
    return tile is None or tile == WALL


def parse_direction(command_text: str) -> str | None:
    command = normalize(command_text)
    return ALIASES.get(command, command) if command in DIRECTIONS or command in ALIASES else None


def apply_command(level: Level, state: GameState, command_text: str) -> GameState:
    if state.finished:
        return replace(state, message="The puzzle is already finished.")

    command = normalize(command_text)
    if command in {"quit", "exit"}:
        return replace(state, finished=True, won=False, message="You leave the puzzle.")

    direction = parse_direction(command)
    if direction is None:
        return replace(state, message="Unknown command. Use north, south, east, west, or quit.")

    delta = DIRECTIONS[direction]
    next_player = add_points(state.player, delta)

    if is_blocked_terrain(level, next_player):
        return replace(state, message="A wall blocks your path.")

    next_crate = state.crate
    if next_player == state.crate:
        pushed_crate = add_points(state.crate, delta)
        if is_blocked_terrain(level, pushed_crate) or pushed_crate == state.player:
            return replace(state, message="The crate cannot move that way.")
        next_crate = pushed_crate

    won = next_crate == level.goal
    message = "The crate slides onto the goal. You win." if won else f"You move {direction}."
    return GameState(
        player=next_player,
        crate=next_crate,
        message=message,
        moves=state.moves + 1,
        finished=won,
        won=won,
    )


def render(level: Level, state: GameState) -> str:
    rows: list[str] = []
    for row_index, row in enumerate(level.tiles):
        cells: list[str] = []
        for column_index, tile in enumerate(row):
            point = Point(row_index, column_index)
            if point == state.player:
                cells.append(PLAYER)
            elif point == state.crate:
                cells.append(CRATE_ON_GOAL if point == level.goal else CRATE)
            else:
                cells.append(tile)
        rows.append("".join(cells))

    status = "won" if state.won else "finished" if state.finished else "playing"
    return (
        f"== {level.title} ==\n"
        f"{'\n'.join(rows)}\n"
        f"Moves: {state.moves}\n"
        f"Status: {status}\n"
        f"{state.message}"
    )


def run_terminal_game() -> None:
    level = parse_level("Crate Training Room", DEFAULT_LEVEL)
    state = starting_state(level)
    print(render(level, state))
    while not state.finished:
        state = apply_command(level, state, input("> "))
        print(render(level, state))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Play or test a small terminal grid puzzle.")
    parser.add_argument("--play", action="store_true", help="Start the interactive terminal puzzle.")
    parser.add_argument("--test", action="store_true", help="Run the built-in tests. This is the default.")
    return parser


class GridPuzzleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.level = parse_level("Test Room", DEFAULT_LEVEL)

    def play(self, commands: list[str]) -> GameState:
        state = starting_state(self.level)
        for command in commands:
            state = apply_command(self.level, state, command)
        return state

    def test_wall_blocks_player(self) -> None:
        state = self.play(["north"])
        self.assertEqual(state.player, self.level.player_start)
        self.assertEqual(state.moves, 0)
        self.assertIn("wall", state.message)

    def test_valid_move_updates_position(self) -> None:
        state = self.play(["south"])
        self.assertEqual(state.player, Point(2, 1))
        self.assertEqual(state.moves, 1)

    def test_crate_can_be_pushed_onto_goal(self) -> None:
        state = self.play(["east", "east", "east"])
        self.assertTrue(state.won)
        self.assertTrue(state.finished)
        self.assertEqual(state.crate, self.level.goal)

    def test_invalid_command_does_not_move(self) -> None:
        state = self.play(["dance"])
        self.assertEqual(state.player, self.level.player_start)
        self.assertEqual(state.crate, self.level.crate_start)
        self.assertEqual(state.moves, 0)

    def test_finished_puzzle_rejects_extra_moves(self) -> None:
        state = self.play(["east", "east", "east", "west"])
        self.assertEqual(state.crate, self.level.goal)
        self.assertTrue(state.won)
        self.assertIn("already finished", state.message)


if __name__ == "__main__":
    args = build_parser().parse_args()
    if args.play:
        run_terminal_game()
    else:
        unittest.main(argv=["grid-puzzle-tests"], exit=False)
```

The default command runs tests so the file is safe for automated checks. Use `--play` when you want the interactive terminal loop. A portfolio version can split this into `level.py`, `state.py`, `rules.py`, `rendering.py`, and `tests.py`.

## ⚠️ Common Mistakes

- Letting the crate move through walls or outside the map.
- Incrementing the move counter when a command is invalid or blocked.
- Treating the crate as terrain instead of moving state.
- Adding many puzzle mechanics before testing the first one.
- Using external level files before validating the built-in level format.

## 💡 Reminder

A puzzle rule is not finished until a test proves the allowed case and the blocked case.

## 🧼 Clean-Code Lens

- Keep the level parser strict and small.
- Keep player and crate positions in game state.
- Keep `input()` only in the terminal loop.
- Add tests before adding more crates or goals.
- Treat future level files as untrusted input that must be validated before play.

## 🧪 Practice Tasks

1. Add a second test level where the crate is blocked by a wall.
2. Add a `reset` command that returns to the starting state.
3. Add a `help` command without changing movement rules.
4. Split the capstone into modules after the tests pass.
5. Write a short project README that explains controls, scope, and test instructions.

## ✅ Knowledge Check

1. Which data type stores row and column positions?
2. Why does the parser replace `P` and `C` with floor in the stored tiles?
3. Which function decides whether a terrain cell blocks movement?
4. What test proves the crate can reach the goal?
5. Why does the capstone default to running tests instead of starting the interactive loop?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  LOOK AT: Point, row, column
END

CHECK 2
BEGIN
  CONSIDER: moving state, static terrain, no duplicate entity storage
END

CHECK 3
BEGIN
  LOOK AT: is_blocked_terrain, tile_at, WALL
END

CHECK 4
BEGIN
  LOOK AT: test_crate_can_be_pushed_onto_goal, east commands, won flag
END

CHECK 5
BEGIN
  CONSIDER: automated verification, CI safety, --play for input
END
```

## 🔗 Resources

- [Official Python 3.14 argparse documentation](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 built-in types: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)

## 🧭 Takeaways

- A grid puzzle combines static terrain, moving state, validated commands, rendering, and tests.
- Collision rules should handle walls, map edges, crates, and goals explicitly.
- A small tested terminal prototype is better portfolio evidence than a larger unverified puzzle.
