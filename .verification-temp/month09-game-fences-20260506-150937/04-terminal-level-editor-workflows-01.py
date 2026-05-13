from dataclasses import dataclass


ALLOWED_TILES = {"#", ".", "P", "E", "*"}


@dataclass(frozen=True)
class LevelData:
    name: str
    rows: tuple[str, ...]


def render_preview(level: LevelData) -> str:
    numbered_rows = []
    for index, row in enumerate(level.rows):
        numbered_rows.append(f"{index:02d} {row}")
    return "\n".join(numbered_rows)


def replace_tile(level: LevelData, row: int, column: int, tile: str) -> LevelData:
    if tile not in ALLOWED_TILES:
        raise ValueError(f"unknown tile: {tile}")
    if not 0 <= row < len(level.rows):
        raise ValueError("row is outside the level")
    if not 0 <= column < len(level.rows[row]):
        raise ValueError("column is outside the level")

    updated_row = level.rows[row][:column] + tile + level.rows[row][column + 1 :]
    updated_rows = level.rows[:row] + (updated_row,) + level.rows[row + 1 :]
    return LevelData(name=level.name, rows=updated_rows)


def apply_command(level: LevelData, command: str) -> LevelData:
    parts = command.split()
    if len(parts) != 4 or parts[0] != "set":
        raise ValueError("expected command shape: set ROW COLUMN TILE")

    try:
        row = int(parts[1])
        column = int(parts[2])
    except ValueError as error:
        raise ValueError("row and column must be whole numbers") from error

    return replace_tile(level, row, column, parts[3])


level = LevelData("editor-room", ("#####", "#P..#", "#..E#", "#####"))
edited = apply_command(level, "set 1 3 *")

print(render_preview(edited))