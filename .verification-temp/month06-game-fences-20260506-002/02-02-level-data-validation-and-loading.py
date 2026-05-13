from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import textwrap
import unittest


ALLOWED_TILES = frozenset({"#", ".", "P", "C", "E"})


@dataclass(frozen=True)
class ParsedLevel:
    title: str
    rows: tuple[str, ...]
    player_count: int
    exit_count: int
    coin_count: int


def safe_child_path(root: Path, requested: str) -> Path:
    base = root.resolve(strict=False)
    candidate = (base / requested).resolve(strict=False)
    try:
        candidate.relative_to(base)
    except ValueError as exc:
        raise ValueError("Level path must stay inside the levels folder.") from exc
    if candidate.suffix != ".txt":
        raise ValueError("Level files must use the .txt extension.")
    return candidate


def validate_level_text(title: str, text: str) -> ParsedLevel:
    rows = tuple(line.rstrip() for line in text.splitlines() if line.strip())
    if not rows:
        raise ValueError("Level must contain at least one row.")

    width = len(rows[0])
    player_count = 0
    exit_count = 0
    coin_count = 0

    for row_number, row in enumerate(rows, start=1):
        if len(row) != width:
            raise ValueError(f"Row {row_number} does not match the first row width.")
        for tile in row:
            if tile not in ALLOWED_TILES:
                raise ValueError(f"Unsupported tile {tile!r} in row {row_number}.")
            player_count += tile == "P"
            exit_count += tile == "E"
            coin_count += tile == "C"

    if player_count != 1:
        raise ValueError("Level must contain exactly one player start tile P.")
    if exit_count != 1:
        raise ValueError("Level must contain exactly one exit tile E.")
    if coin_count < 1:
        raise ValueError("Level must contain at least one collectible C.")
    return ParsedLevel(title, rows, player_count, exit_count, coin_count)


def parse_manifest(manifest_json: str, root: Path) -> tuple[tuple[str, Path], ...]:
    data = json.loads(manifest_json)
    if not isinstance(data, dict) or not isinstance(data.get("levels"), list):
        raise ValueError("Manifest must contain a levels list.")

    entries: list[tuple[str, Path]] = []
    for index, item in enumerate(data["levels"], start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Manifest level {index} must be an object.")
        title = item.get("title")
        file_name = item.get("file")
        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"Manifest level {index} needs a title.")
        if not isinstance(file_name, str):
            raise ValueError(f"Manifest level {index} needs a file string.")
        entries.append((title, safe_child_path(root, file_name)))
    return tuple(entries)


class LevelValidationTests(unittest.TestCase):
    def test_valid_text_level_is_summarized(self) -> None:
        parsed = validate_level_text(
            "Garden",
            textwrap.dedent('''
            ####
            #PC#
            #.E#
            ####
            '''),
        )
        self.assertEqual(parsed.coin_count, 1)
        self.assertEqual(parsed.player_count, 1)

    def test_unknown_tile_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "Unsupported tile"):
            validate_level_text("Broken", "###\n#P?\n#CE")

    def test_manifest_path_must_stay_under_root(self) -> None:
        manifest = '{"levels": [{"title": "Escape", "file": "../secret.txt"}]}'
        with self.assertRaisesRegex(ValueError, "inside the levels folder"):
            parse_manifest(manifest, Path("game/levels"))

    def test_manifest_accepts_local_text_paths(self) -> None:
        manifest = '{"levels": [{"title": "Garden", "file": "garden.txt"}]}'
        entries = parse_manifest(manifest, Path("game/levels"))
        self.assertEqual(entries[0][0], "Garden")
        self.assertTrue(str(entries[0][1]).endswith("garden.txt"))


if __name__ == "__main__":
    unittest.main()
