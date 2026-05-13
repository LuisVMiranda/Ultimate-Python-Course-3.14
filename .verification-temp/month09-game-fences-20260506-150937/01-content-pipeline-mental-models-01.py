from dataclasses import dataclass


ALLOWED_TILES = {"#", ".", "P", "E", "*"}


@dataclass(frozen=True)
class LevelDraft:
    name: str
    rows: tuple[str, ...]
    author: str = "course"


def validate_source_rows(rows: tuple[str, ...]) -> list[str]:
    problems: list[str] = []
    if not rows:
        problems.append("level must contain at least one row")
        return problems

    expected_width = len(rows[0])
    if expected_width == 0:
        problems.append("rows must not be empty")

    for row_number, row in enumerate(rows, start=1):
        if len(row) != expected_width:
            problems.append(f"row {row_number} has a different width")
        unknown = set(row) - ALLOWED_TILES
        if unknown:
            problems.append(f"row {row_number} uses unknown tiles: {sorted(unknown)}")

    player_count = sum(row.count("P") for row in rows)
    exit_count = sum(row.count("E") for row in rows)
    if player_count != 1:
        problems.append("level must contain exactly one player start")
    if exit_count < 1:
        problems.append("level must contain at least one exit")
    return problems


draft = LevelDraft(
    name="starter-room",
    rows=(
        "#####",
        "#P.*#",
        "#..E#",
        "#####",
    ),
)

issues = validate_source_rows(draft.rows)
print("ready for pipeline" if not issues else issues)