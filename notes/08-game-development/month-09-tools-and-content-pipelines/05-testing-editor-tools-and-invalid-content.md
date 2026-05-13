# Testing Editor Tools And Invalid Content

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why editor tools deserve tests.
- Write tests for invalid level rows and bad edit commands.
- Verify that serialization round trips preserve level meaning.
- Use tests to protect designers from broken saves.

## 🧠 Layman Explanation

A game editor is like a workshop tool. If the measuring tool is wrong, every object built with it can be wrong too. Tests check the measuring tool before you build more content on top of it.

> Key mental model: content tools multiply their mistakes, so test the tool before trusting its output.

## 🌍 Why This Matters

Players may never see the editor, but they feel the results. Broken tools create impossible levels, missing exits, corrupted save files, or confusing handoffs between team members. Testing parsers and editor commands is often cheaper than manually opening every level after every change.

## 📚 Concept Walkthrough

| Test Target | Risk It Catches | Example Assertion |
|---|---|---|
| Parser | Bad content enters the game | Unknown tiles raise `ValueError` |
| Editor command | Tool applies unsafe changes | Out-of-bounds edit fails |
| Serializer | Saves damage content | Loaded level equals original |
| Validator | Required gameplay rule missing | Level has one player and one exit |

## 💻 Code Example

```python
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
```

These tests do not prove the whole game is fun. They prove the tool respects the level contract before the content reaches the game loop.

## ⚠️ Common Mistakes

- Testing only the happy path.
- Treating editor code as less important because players do not see it.
- Writing tests that depend on a graphics window for pure data behavior.
- Saving invalid edited data and hoping the game catches it later.
- Forgetting corrupt or old files when schema versions change.

## 💡 Reminder

When content tools fail, they can create many broken levels quickly.

## 🧼 Clean-Code Lens

- Test parser, validator, serializer, and editor commands separately.
- Use small fixtures that clearly show the edge case.
- Assert failure for unsafe edits.
- Keep window, sound, and graphics out of pure data tests.

## 🧪 Practice Tasks

1. Add a test for a level with two player starts.
2. Add a test for a row that is shorter than the first row.
3. Add a test for unsupported `schema_version`.
4. Explain why round-trip equality is useful.
5. Add a test that verifies a valid tile edit succeeds.

## ✅ Knowledge Check

1. Why do editor tools deserve tests?
2. What does the round-trip test protect?
3. Why should invalid content tests use `assertRaises()`?
4. Why are graphics-window tests unnecessary for this lesson?
5. Which test protects the rule that every level needs an exit?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: two P tiles, validate_level, ValueError
END

TASK 2
BEGIN
  CONSIDER: ragged row, width comparison, expected failure
END

TASK 3
BEGIN
  CONSIDER: schema_version, from_json, unsupported version
END

TASK 4
BEGIN
  CONSIDER: save, load, compare, no silent data loss
END

TASK 5
BEGIN
  CONSIDER: set_tile, valid position, expected updated rows
END
```

## 🔗 Resources

- [Official Python documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [pygame-ce documentation: tests](https://pyga.me/docs/ref/tests.html)

## 🧭 Takeaways

- Tool tests protect every level created by that tool.
- Invalid content is not an afterthought; it is part of the test plan.
- Round-trip tests catch save/load disagreement.
- Pure data behavior should be tested without opening graphics or audio systems.
