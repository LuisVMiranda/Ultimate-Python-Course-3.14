import json
from dataclasses import dataclass
from pathlib import Path


ALLOWED_TILES = {"#", ".", "P", "E", "*"}


@dataclass(frozen=True)
class LevelData:
    name: str
    rows: tuple[str, ...]


def validate_level(level: LevelData) -> None:
    if not level.name.strip():
        raise ValueError("level name is required")
    if not level.rows:
        raise ValueError("level rows are required")

    width = len(level.rows[0])
    for row in level.rows:
        if len(row) != width:
            raise ValueError("all rows must have the same width")
        if set(row) - ALLOWED_TILES:
            raise ValueError("unknown tile symbol")

    if sum(row.count("P") for row in level.rows) != 1:
        raise ValueError("level needs exactly one player start")
    if sum(row.count("E") for row in level.rows) < 1:
        raise ValueError("level needs at least one exit")


def render_preview(level: LevelData) -> str:
    validate_level(level)
    return "\n".join(f"{index:02d} {row}" for index, row in enumerate(level.rows))


def replace_tile(level: LevelData, row: int, column: int, tile: str) -> LevelData:
    if tile not in ALLOWED_TILES:
        raise ValueError("unknown tile symbol")
    if not 0 <= row < len(level.rows):
        raise ValueError("row outside level")
    if not 0 <= column < len(level.rows[row]):
        raise ValueError("column outside level")

    updated_row = level.rows[row][:column] + tile + level.rows[row][column + 1 :]
    updated = LevelData(level.name, level.rows[:row] + (updated_row,) + level.rows[row + 1 :])
    validate_level(updated)
    return updated


def apply_command(level: LevelData, command: str) -> LevelData:
    parts = command.split()
    if len(parts) != 4 or parts[0] != "set":
        raise ValueError("expected: set ROW COLUMN TILE")
    try:
        row = int(parts[1])
        column = int(parts[2])
    except ValueError as error:
        raise ValueError("row and column must be whole numbers") from error
    return replace_tile(level, row, column, parts[3])


def to_json_text(level: LevelData) -> str:
    validate_level(level)
    payload = {"schema_version": 1, "name": level.name, "rows": list(level.rows)}
    return json.dumps(payload, indent=2, sort_keys=True)


def from_json_text(raw_text: str) -> LevelData:
    payload = json.loads(raw_text)
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ValueError("unsupported level file")
    name = payload.get("name")
    rows = payload.get("rows")
    if not isinstance(name, str) or not isinstance(rows, list):
        raise ValueError("level file has the wrong shape")
    if not all(isinstance(row, str) for row in rows):
        raise ValueError("level rows must be strings")
    level = LevelData(name, tuple(rows))
    validate_level(level)
    return level


def safe_project_path(project_root: Path, relative_name: str) -> Path:
    root = project_root.resolve()
    target = (root / relative_name).resolve()
    if root != target and root not in target.parents:
        raise ValueError("target path escapes the project folder")
    if target.suffix != ".json":
        raise ValueError("level files must use .json")
    return target


def save_level(project_root: Path, relative_name: str, level: LevelData) -> Path:
    target = safe_project_path(project_root, relative_name)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(to_json_text(level), encoding="utf-8")
    return target


def load_level(path: Path) -> LevelData:
    return from_json_text(path.read_text(encoding="utf-8"))


def run_demo(project_root: Path) -> None:
    level = LevelData("capstone-room", ("#####", "#P..#", "#..E#", "#####"))
    level = apply_command(level, "set 1 3 *")
    saved_path = save_level(project_root, "levels/capstone-room.json", level)
    loaded = load_level(saved_path)

    print(render_preview(loaded))
    print(f"round trip ok: {loaded == level}")


if __name__ == "__main__":
    run_demo(Path(".verification-temp") / "month09-capstone-demo")