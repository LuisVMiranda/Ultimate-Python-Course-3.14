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