import json
import unittest
from dataclasses import dataclass


ALLOWED_TILES = {"#", ".", "P", "E", "*"}


@dataclass(frozen=True)
class LevelData:
    name: str
    rows: tuple[str, ...]


def validate_level(level: LevelData) -> None:
    if not level.rows:
        raise ValueError("rows are required")
    width = len(level.rows[0])
    for row in level.rows:
        if len(row) != width:
            raise ValueError("ragged rows are not allowed")
        if set(row) - ALLOWED_TILES:
            raise ValueError("unknown tile symbol")
    if sum(row.count("P") for row in level.rows) != 1:
        raise ValueError("exactly one player is required")
    if sum(row.count("E") for row in level.rows) < 1:
        raise ValueError("at least one exit is required")


def to_json(level: LevelData) -> str:
    validate_level(level)
    payload = {"schema_version": 1, "name": level.name, "rows": list(level.rows)}
    return json.dumps(payload, sort_keys=True)


def from_json(raw_text: str) -> LevelData:
    payload = json.loads(raw_text)
    if payload.get("schema_version") != 1:
        raise ValueError("unsupported schema")
    level = LevelData(name=payload["name"], rows=tuple(payload["rows"]))
    validate_level(level)
    return level


def set_tile(level: LevelData, row: int, column: int, tile: str) -> LevelData:
    if not 0 <= row < len(level.rows):
        raise ValueError("row outside level")
    if not 0 <= column < len(level.rows[row]):
        raise ValueError("column outside level")
    updated_row = level.rows[row][:column] + tile + level.rows[row][column + 1 :]
    updated = LevelData(level.name, level.rows[:row] + (updated_row,) + level.rows[row + 1 :])
    validate_level(updated)
    return updated


class EditorToolTests(unittest.TestCase):
    def test_round_trip_preserves_level(self) -> None:
        level = LevelData("test-room", ("#####", "#P.*#", "#..E#", "#####"))
        self.assertEqual(from_json(to_json(level)), level)

    def test_unknown_tile_is_rejected(self) -> None:
        level = LevelData("bad-room", ("#####", "#P.X#", "#..E#", "#####"))
        with self.assertRaises(ValueError):
            validate_level(level)

    def test_editor_cannot_delete_only_exit(self) -> None:
        level = LevelData("exit-room", ("#####", "#P..#", "#..E#", "#####"))
        with self.assertRaises(ValueError):
            set_tile(level, 2, 3, ".")


if __name__ == "__main__":
    unittest.main()