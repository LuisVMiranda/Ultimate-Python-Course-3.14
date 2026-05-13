# Level Data Editor Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine level schemas, command editing, validation, and serialization.
- Keep saved level files inside a known project folder.
- Demonstrate a level editor workflow without requiring graphics.
- Explain how this capstone prepares future game tooling.

## 🧠 Layman Explanation

The capstone is a tiny workshop for level data. It starts with a known level, applies safe commands, previews the result, saves JSON, reloads JSON, and checks that the loaded level still means the same thing.

> Key mental model: a good tool makes the right path easy and the dangerous path hard.

## 🌍 Why This Matters

Professional game teams depend on tools. Even when a game is small, a reliable editor can make iteration faster: change the level, validate it, preview it, save it, and test it. This capstone stays standard-library-first so learners focus on contracts before adding a graphical editor later.

## 📚 Concept Walkthrough

| Capstone Part | Responsibility | Safety Habit |
|---|---|---|
| `LevelData` | Stores level content | Immutable rows |
| `validate_level()` | Enforces schema | Rejects broken levels before save |
| `apply_command()` | Applies one edit | Checks command shape and bounds |
| `safe_project_path()` | Controls file target | Keeps writes inside project folder |
| `run_demo()` | Shows workflow | Saves, reloads, and compares |

## 💻 Code Example

```python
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
```

This capstone writes to a workspace-local demonstration folder when run as shown. A real game project would make the project root explicit through a command-line argument and still keep the same path boundary checks.

## ⚠️ Common Mistakes

- Letting a relative path such as `../../other-file.json` escape the project folder.
- Saving before validation.
- Mixing editor commands with rendering or player input.
- Ignoring schema versions because the first editor version feels simple.
- Writing to disk every frame instead of saving on deliberate tool actions.

## 💡 Reminder

Editor tools should be fast to use, strict about data, and careful with files.

## 🧼 Clean-Code Lens

- Keep path safety in one function.
- Validate before every save.
- Make file formats explicit and versioned.
- Keep the capstone demo deterministic so learners can test it repeatedly.

## 🧪 Practice Tasks

1. Add a `levels/backup/` save option that still stays under the project root.
2. Add a command that places an exit only if at least one player start still exists.
3. Add a maximum file-size check before loading JSON.
4. Write a README snippet that explains the level JSON schema.
5. Sketch how a future graphical editor could call the same `apply_command()` logic.

## ✅ Knowledge Check

1. Which function prevents writes outside the project folder?
2. Why does `save_level()` call serialization instead of writing dictionaries directly?
3. What does the final equality check prove?
4. Why should the demo avoid opening a game window?
5. Why is saving every frame a poor editor design?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: relative path, safe_project_path, .json suffix
END

TASK 2
BEGIN
  CONSIDER: validate after edit, player count, exit count
END

TASK 3
BEGIN
  CONSIDER: read bytes, limit, reject before json.loads
END

TASK 4
BEGIN
  CONSIDER: schema_version, name, rows, allowed tiles
END

TASK 5
BEGIN
  CONSIDER: same data functions, different interface, no duplicate rules
END
```

## 🔗 Resources

- [Official Python documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [pygame-ce documentation: draw](https://pyga.me/docs/ref/draw.html)

## 🧭 Takeaways

- A level editor is a real engineering tool, not a throwaway script.
- File boundaries, validation, and round trips protect player-facing content.
- Standard-library code can teach the core pipeline before graphics are added.
- Future graphical editors should reuse the same validated data functions.
