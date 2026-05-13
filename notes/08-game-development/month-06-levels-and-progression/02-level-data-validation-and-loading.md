# Level Data Validation and Loading

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why level data is boundary input.
- Validate simple text levels before using them.
- Use `pathlib.Path` safely for future local level files.
- Parse a tiny level manifest without trusting arbitrary paths.

## 🧠 Layman Explanation

Level data is like a recipe. If the recipe says "use three cups of walls and one player start," the game can follow it. If the recipe is missing the player, has uneven rows, or points outside the project folder, the game should stop and explain the problem.

Even when levels are local files written by you, they are still input. A typo in a level can crash a game just like a bad command can crash a script. Professional code checks the recipe before cooking.

> Key mental model: load level data at the door, inspect it, then let the game trust the cleaned version.

## 🌍 Why This Matters

As games grow, designers often want levels outside the main code file. That is useful, but it creates a boundary. The game must know which folders are allowed, which file formats are expected, which tile symbols are legal, and what makes a level playable.

| Boundary | Risk | Safer Habit |
|---|---|---|
| Text level rows | Uneven map causes wrong coordinates | Require same row width |
| Tile symbols | Unknown symbols create missing behavior | Allowlist every symbol |
| Player start | No start or many starts confuse spawning | Require exactly one `P` |
| Local file path | Path escapes project folder | Resolve under a known root |
| Manifest JSON | Missing fields or wrong types | Validate before use |

## 📚 Concept Walkthrough

This lesson uses built-in strings and a fake manifest so it remains runnable anywhere. The same validation habits apply when you later read from disk:

1. Resolve a requested path under a known level folder.
2. Parse the manifest or text.
3. Validate shape, symbols, and required objects.
4. Convert raw data into a clean Python object.

## 💻 Code Example

```python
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
```

This code validates paths even though it does not read the files yet. That is a useful security and reliability habit: decide what is allowed before opening anything.

## ⚠️ Common Mistakes

- Treating local level files as automatically safe.
- Allowing unknown tile characters and hoping the renderer ignores them.
- Letting `../` paths escape the intended level folder.
- Opening files before checking extension, path, and expected structure.
- Giving learners a level format with no clear error messages.

## 💡 Reminder

Validation is not only for hostile input. It also protects you from your own typos.

## 🧼 Clean-Code Lens

- Keep allowed tile symbols in one constant.
- Use `Path.resolve()` plus `relative_to()` to enforce a local root.
- Raise specific `ValueError` messages that help a level designer fix the data.
- Parse JSON into ordinary Python structures, then validate types explicitly.
- Keep file loading separate from level gameplay rules.

## 🧪 Practice Tasks

1. Add a `T` trap tile and update the allowed tile list.
2. Reject levels wider than 40 columns or taller than 30 rows.
3. Add a `difficulty` field to the manifest and validate it against allowed choices.
4. Write a test for a level with two player starts.
5. Explain why `safe_child_path()` should run before `Path.read_text()`.

## ✅ Knowledge Check

1. Why is level data considered boundary input?
2. What does `safe_child_path()` protect against?
3. Why should every row have the same width?
4. Why does the parser require exactly one `P` and one `E`?
5. Why does this lesson validate a manifest without reading files?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: typo, external file, malformed data, future user content
END

CHECK 2
BEGIN
  WATCH: project root, relative_to, path traversal, .txt extension
END

CHECK 3
BEGIN
  LOOK AT: grid coordinates, row/column math, rendering alignment
END

CHECK 4
BEGIN
  REQUIRE: single spawn, single objective exit
END

CHECK 5
BEGIN
  NOTICE: safe architecture first, no filesystem dependency needed
END
```

## 🔗 Resources

- [Official Python 3.14 pathlib documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 json documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [pygame-ce Rect documentation](https://pyga.me/docs/ref/rect.html)

## 🧭 Takeaways

- Level files should be treated as input boundaries.
- Text level formats need shape, symbol, and objective validation.
- Safe path handling belongs before file reading, not after.
