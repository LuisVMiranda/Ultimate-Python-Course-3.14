# Walls, Goals, and Collision Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain collision as a rule that blocks or changes movement.
- Represent walls and goals in a grid.
- Prevent movement outside the map.
- Keep collision checks separate from command parsing.

## 🧠 Layman Explanation

Collision means the game asks, "What is already in the square the player wants to enter?" If the square is open floor, the player can move. If the square is a wall, the player should stay put. If the square is a goal, the player may move and possibly win.

Collision does not have to mean fancy physics. In a grid puzzle, collision starts as a simple question about the next cell.

> Key mental model: collision is the rule that decides whether the next square accepts the move.

## 🌍 Why This Matters

Games feel broken when collision rules are unclear. A player should not walk through walls, leave the map, or win by standing next to a goal when the rules say they must stand on it.

| Collision Situation | Expected Behavior | Bug If Missing |
|---|---|---|
| Move into wall | Stay in place | Player walks through barriers |
| Move outside map | Stay in place | Index error or invisible player |
| Move onto goal | Move and mark win | Goal does nothing |
| Move onto floor | Move normally | Controls feel inconsistent |

The same idea later applies to platforms, projectiles, enemies, pickups, and level boundaries.

## 📚 Concept Walkthrough

A beginner grid can use small character tiles:

| Tile | Meaning |
|---|---|
| `#` | Wall |
| `.` | Floor |
| `G` | Goal |
| `P` | Player start in source data |

The level parser can find the player start and convert the rest of the map into stable terrain. That way the player is not stored twice.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass, replace


WALL = "#"
FLOOR = "."
GOAL = "G"
START = "P"


@dataclass(frozen=True)
class Point:
    row: int
    column: int


@dataclass(frozen=True)
class Level:
    tiles: tuple[str, ...]
    start: Point
    goal: Point


@dataclass(frozen=True)
class GameState:
    player: Point
    message: str
    won: bool = False


def parse_level(lines: list[str]) -> Level:
    if not lines:
        raise ValueError("Level must contain at least one row.")

    width = len(lines[0])
    starts: list[Point] = []
    goals: list[Point] = []
    cleaned: list[str] = []

    for row_index, line in enumerate(lines):
        if len(line) != width:
            raise ValueError("Every level row must have the same width.")
        row_tiles = []
        for column_index, tile in enumerate(line):
            point = Point(row_index, column_index)
            if tile == START:
                starts.append(point)
                row_tiles.append(FLOOR)
            elif tile == GOAL:
                goals.append(point)
                row_tiles.append(GOAL)
            elif tile in {WALL, FLOOR}:
                row_tiles.append(tile)
            else:
                raise ValueError(f"Unsupported tile: {tile!r}")
        cleaned.append("".join(row_tiles))

    if len(starts) != 1:
        raise ValueError("Level must contain exactly one player start.")
    if len(goals) != 1:
        raise ValueError("Level must contain exactly one goal.")

    return Level(tiles=tuple(cleaned), start=starts[0], goal=goals[0])


def tile_at(level: Level, point: Point) -> str | None:
    if point.row < 0 or point.row >= len(level.tiles):
        return None
    if point.column < 0 or point.column >= len(level.tiles[0]):
        return None
    return level.tiles[point.row][point.column]


def try_enter(level: Level, state: GameState, next_point: Point) -> GameState:
    tile = tile_at(level, next_point)
    if tile is None:
        return replace(state, message="A map edge blocks your path.")
    if tile == WALL:
        return replace(state, message="A wall blocks your path.")
    if tile == GOAL:
        return GameState(player=next_point, message="You reached the goal.", won=True)
    return GameState(player=next_point, message="You move onto open floor.")


if __name__ == "__main__":
    level = parse_level([
        "#####",
        "#P.G#",
        "#####",
    ])
    state = GameState(player=level.start, message="Ready.")
    print(try_enter(level, state, Point(1, 2)))
    print(try_enter(level, state, Point(0, 1)))
    print(try_enter(level, state, Point(1, 3)))
```

The collision function receives a proposed position. It does not care whether that position came from a keyboard command, a test, or a future controller button.

## ⚠️ Common Mistakes

- Letting the player move before checking the target tile.
- Storing the player both in the level text and in game state after parsing.
- Forgetting to reject rows with different lengths.
- Treating unknown level characters as floor.
- Letting out-of-bounds movement reach list indexing.

## 💡 Reminder

Collision checks should protect the map before Python indexing happens.

## 🧼 Clean-Code Lens

- Parse level data once before gameplay.
- Keep terrain tiles separate from moving entities.
- Return helpful feedback for blocked moves.
- Reject malformed levels early.
- Test walls, map edges, floor, and goals separately.

## 🧪 Practice Tasks

1. Add a `WATER` tile that blocks movement with a different message.
2. Write down why the player start becomes floor after parsing.
3. Add a level validation rule that rejects rows wider than `20` cells.
4. Test a move outside the left edge of the map.
5. Explain why `tile_at()` returns `None` instead of raising an index error.

## ✅ Knowledge Check

1. What does collision mean in a grid puzzle?
2. Why should malformed level tiles raise an error?
3. What tile does the parser store where `P` appeared?
4. Which function prevents out-of-bounds indexing?
5. Why does `try_enter()` receive a proposed position instead of a command string?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: target square, wall, floor, goal, blocked movement
END

CHECK 2
BEGIN
  WATCH: hidden data bugs, accidental floor, unclear rules
END

CHECK 3
BEGIN
  LOOK AT: START handling, FLOOR, player stored in GameState
END

CHECK 4
BEGIN
  LOOK AT: tile_at, None, row and column checks
END

CHECK 5
BEGIN
  CONSIDER: separation of parser, movement, collision
END
```

## 🔗 Resources

- [Official Python 3.14 tutorial: errors and exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 built-in types: text sequence type](https://docs.python.org/3.14/library/stdtypes.html#text-sequence-type-str)

## 🧭 Takeaways

- Collision starts with checking the target cell before moving.
- Level parsers should reject unclear or malformed maps.
- Keeping terrain and moving state separate makes puzzle rules easier to extend.
