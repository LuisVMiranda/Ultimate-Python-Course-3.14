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