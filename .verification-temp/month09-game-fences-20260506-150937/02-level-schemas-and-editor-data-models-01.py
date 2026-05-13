from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class Point:
    row: int
    column: int


@dataclass(frozen=True)
class LevelData:
    name: str
    rows: tuple[str, ...]
    player_start: Point
    exits: tuple[Point, ...]
    collectibles: tuple[Point, ...]

    @property
    def width(self) -> int:
        return len(self.rows[0])

    @property
    def height(self) -> int:
        return len(self.rows)


def find_tiles(rows: tuple[str, ...], symbol: str) -> tuple[Point, ...]:
    found: list[Point] = []
    for row_index, row in enumerate(rows):
        for column_index, tile in enumerate(row):
            if tile == symbol:
                found.append(Point(row_index, column_index))
    return tuple(found)


def parse_level(name: str, rows: tuple[str, ...]) -> LevelData:
    player_starts = find_tiles(rows, "P")
    exits = find_tiles(rows, "E")
    collectibles = find_tiles(rows, "*")

    if len(player_starts) != 1:
        raise ValueError("level requires exactly one player start")
    if not exits:
        raise ValueError("level requires at least one exit")

    return LevelData(
        name=name.strip(),
        rows=rows,
        player_start=player_starts[0],
        exits=exits,
        collectibles=collectibles,
    )


level = parse_level(
    "training-yard",
    (
        "#####",
        "#P.*#",
        "#..E#",
        "#####",
    ),
)

print(level.name, level.width, level.height, level.player_start)