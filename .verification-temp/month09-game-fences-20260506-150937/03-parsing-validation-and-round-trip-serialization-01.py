import json
from dataclasses import dataclass


MAX_LEVEL_BYTES = 4_000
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
            raise ValueError("level contains unknown tile symbols")

    if sum(row.count("P") for row in level.rows) != 1:
        raise ValueError("level requires exactly one player start")
    if sum(row.count("E") for row in level.rows) < 1:
        raise ValueError("level requires at least one exit")


def level_to_dict(level: LevelData) -> dict[str, object]:
    validate_level(level)
    return {"schema_version": 1, "name": level.name, "rows": list(level.rows)}


def level_from_dict(data: dict[str, object]) -> LevelData:
    if data.get("schema_version") != 1:
        raise ValueError("unsupported level schema version")
    name = data.get("name")
    rows = data.get("rows")
    if not isinstance(name, str) or not isinstance(rows, list):
        raise ValueError("level JSON has the wrong shape")
    if not all(isinstance(row, str) for row in rows):
        raise ValueError("level rows must be strings")

    level = LevelData(name=name, rows=tuple(rows))
    validate_level(level)
    return level


def load_level_json(raw_text: str) -> LevelData:
    if len(raw_text.encode("utf-8")) > MAX_LEVEL_BYTES:
        raise ValueError("level file is too large for this beginner editor")
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as error:
        raise ValueError("level file is not valid JSON") from error
    if not isinstance(data, dict):
        raise ValueError("level JSON must contain an object")
    return level_from_dict(data)


original = LevelData("round-trip-room", ("#####", "#P.*#", "#..E#", "#####"))
saved_text = json.dumps(level_to_dict(original), indent=2, sort_keys=True)
loaded = load_level_json(saved_text)

print(original == loaded)