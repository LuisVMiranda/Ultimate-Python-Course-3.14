from __future__ import annotations

from dataclasses import dataclass


WALL = "#"
FLOOR = "."
GOAL = "G"
PLAYER = "P"


@dataclass(frozen=True)
class Point:
    row: int
    column: int


@dataclass(frozen=True)
class Level:
    tiles: tuple[str, ...]
    title: str


@dataclass(frozen=True)
class GameState:
    player: Point
    message: str
    won: bool = False


def render(level: Level, state: GameState) -> str:
    rendered_rows: list[str] = []
    for row_index, row in enumerate(level.tiles):
        cells: list[str] = []
        for column_index, tile in enumerate(row):
            if state.player == Point(row_index, column_index):
                cells.append(PLAYER)
            else:
                cells.append(tile)
        rendered_rows.append("".join(cells))

    status = "won" if state.won else "playing"
    return (
        f"== {level.title} ==\n"
        f"{'\n'.join(rendered_rows)}\n"
        f"Status: {status}\n"
        f"{state.message}"
    )


if __name__ == "__main__":
    level = Level(
        title="Training Room",
        tiles=(
            "#####",
            "#...#",
            "#.G.#",
            "#####",
        ),
    )
    state = GameState(player=Point(1, 2), message="You are standing on open floor.")
    print(render(level, state))