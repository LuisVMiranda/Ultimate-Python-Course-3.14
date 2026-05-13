# Coordinate Systems and Grid Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain grid coordinates in everyday language.
- Represent positions with row and column values.
- Check whether a position is inside a grid.
- Avoid common bugs caused by mixing rows, columns, x, and y.

## 🧠 Layman Explanation

A grid is like a sheet of graph paper. Each square has an address. In many terminal games, that address is written as row first, then column. The row tells you how far down the player is. The column tells you how far across the player is.

If the player is at row `2`, column `3`, you can imagine counting down two lines and then moving three spaces to the right.

> Key mental model: a grid position is an address, and movement changes that address by a small amount.

## 🌍 Why This Matters

Coordinates appear in almost every game. Even when a game later uses images, sprites, cameras, or physics engines, the project still needs a clear way to answer basic questions:

| Question | Grid Example | Professional Benefit |
|---|---|---|
| Where is the player? | `Point(row=1, column=2)` | Clear state |
| Is this square legal? | `0 <= row < height` | Fewer crashes |
| What changes after moving north? | Row decreases by 1 | Predictable movement |
| What should be drawn here? | Player, wall, floor, or goal | Reliable rendering |

Grid thinking also appears in board games, tile maps, pathfinding, level editors, spreadsheets, seating charts, and warehouse simulations.

## 📚 Concept Walkthrough

Python lists are often indexed as `grid[row][column]`. That means the first index chooses the line, and the second index chooses the character or cell on that line.

| Term | Plain Definition | Puzzle Example |
|---|---|---|
| Row | Vertical position from top to bottom | `0` is the top line |
| Column | Horizontal position from left to right | `0` is the leftmost cell |
| Bounds | The legal area of the map | Rows `0` through `height - 1` |
| Point | A named position | Player location or goal location |

Use a small data type instead of passing loose pairs of numbers everywhere. Clear names prevent many beginner mistakes.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Point:
    row: int
    column: int


@dataclass(frozen=True)
class GridSize:
    height: int
    width: int


def is_inside(point: Point, size: GridSize) -> bool:
    return 0 <= point.row < size.height and 0 <= point.column < size.width


def move_by(point: Point, row_delta: int, column_delta: int) -> Point:
    return Point(point.row + row_delta, point.column + column_delta)


def describe(point: Point, size: GridSize) -> str:
    status = "inside" if is_inside(point, size) else "outside"
    return f"Point {point.row},{point.column} is {status} the {size.height}x{size.width} grid."


if __name__ == "__main__":
    board = GridSize(height=4, width=6)
    player = Point(row=1, column=2)
    north = move_by(player, row_delta=-1, column_delta=0)
    west_too_far = move_by(player, row_delta=0, column_delta=-3)

    print(describe(player, board))
    print(describe(north, board))
    print(describe(west_too_far, board))
```

This example uses `frozen=True` so a point behaves like a fixed address. Instead of changing a `Point` in place, movement creates a new `Point`.

## ⚠️ Common Mistakes

- Writing `grid[column][row]` when the data is organized as `grid[row][column]`.
- Forgetting that indexes start at `0`.
- Allowing negative rows or columns by accident.
- Checking only the height and forgetting the width.
- Using unnamed tuples like `(2, 3)` everywhere until the code becomes hard to read.

## 💡 Reminder

Choose one coordinate convention early and use it everywhere.

## 🧼 Clean-Code Lens

- Use names such as `row` and `column` instead of vague names such as `x` and `y` in terminal grids.
- Keep bounds checks in a helper function.
- Return new positions instead of mutating hidden global state.
- Keep grid size separate from player position.
- Write small examples before building a full game loop.

## 🧪 Practice Tasks

1. Create a `Point` for the bottom-right cell of a `5x5` grid.
2. Write a `move_south()` helper that increases the row by `1`.
3. Test whether `Point(row=-1, column=0)` is inside a `3x3` grid.
4. Explain why `Point(row=3, column=0)` is outside a grid with height `3`.
5. Draw a tiny `4x4` grid on paper and label the coordinates of each corner.

## ✅ Knowledge Check

1. In `grid[row][column]`, what does the first index choose?
2. Why is row `0` valid but row `height` invalid?
3. What does `move_by(player, -1, 0)` represent?
4. Why can a named `Point` be clearer than a tuple?
5. Which helper checks whether a point is legal for a grid size?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: line, vertical position, row
END

CHECK 2
BEGIN
  WATCH: zero-based indexing, last legal row is height minus one
END

CHECK 3
BEGIN
  CONSIDER: north movement, row decreases, column stays same
END

CHECK 4
BEGIN
  CONSIDER: readable names, fewer order mistakes, clearer function signatures
END

CHECK 5
BEGIN
  LOOK AT: is_inside, GridSize
END
```

## 🔗 Resources

- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 tutorial: data structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [Official Python 3.14 built-in types: sequence types](https://docs.python.org/3.14/library/stdtypes.html#sequence-types-list-tuple-range)

## 🧭 Takeaways

- Grid positions work best when row and column are named clearly.
- Bounds checks protect movement, rendering, and future level loading.
- A tiny `Point` type makes later collision logic easier to reason about.
