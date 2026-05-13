# Terminal Level Editor Workflows

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain an editor command as a small requested change.
- Apply validated edit commands to level rows.
- Render a readable terminal preview.
- Keep command parsing separate from file saving and game rendering.

## 🧠 Layman Explanation

An editor is a loop of "show me the level, accept one safe change, show me the result." A terminal editor can be simple, but it still needs rules. A command such as `set 2 3 *` should mean one exact thing and fail clearly when it is outside the level.

> Key mental model: editor commands are player input for tools, so they need the same care as game input.

## 🌍 Why This Matters

Game developers build small tools constantly: level checkers, asset validators, build helpers, save inspectors, and debug menus. These tools should be boring in the best way. A command should not write outside the project, accept unknown symbols, or mutate hidden state that tests cannot inspect.

## 📚 Concept Walkthrough

| Editor Step | Purpose | Good Habit |
|---|---|---|
| Preview | Show current level | Use a stable render function |
| Parse command | Understand requested edit | Reject wrong command shapes |
| Validate edit | Protect the schema | Check bounds and symbols |
| Apply edit | Produce new level data | Return a new value |

## 💻 Code Example

```python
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
```

This example returns a new `LevelData` instead of editing the original object. That makes undo, testing, and comparison easier later.

## ⚠️ Common Mistakes

- Parsing commands and saving files in the same function.
- Letting a bad command partially mutate the level before failing.
- Using one-based rows in some places and zero-based rows in others.
- Forgetting that future commands may come from a file, not only a trusted person typing.
- Rebuilding expensive previews when only one small tile changed.

## 💡 Reminder

A level editor command should either apply completely or fail without changing the level.

## 🧼 Clean-Code Lens

- Keep commands small and explicit.
- Return updated data rather than mutating globals.
- Validate bounds before changing rows.
- Use preview functions for human feedback, not for validation.

## 🧪 Practice Tasks

1. Add an `erase ROW COLUMN` command that places `.`.
2. Add a `wall ROW COLUMN` shortcut for placing `#`.
3. Write a command help table for beginner users.
4. Explain how immutable level data helps undo.
5. Add a rule that prevents deleting the only exit.

## ✅ Knowledge Check

1. Why is command parsing a boundary?
2. What should happen when an edit is outside the level?
3. Why does `replace_tile()` return a new `LevelData`?
4. Which function is responsible for human-readable preview output?
5. Why should file saving stay outside `apply_command()`?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: command shape, default tile, reuse replace_tile
END

TASK 2
BEGIN
  CONSIDER: shortcut command, same validation path
END

TASK 3
BEGIN
  CONSIDER: command, arguments, example, error wording
END

TASK 4
BEGIN
  CONSIDER: previous value, history stack, no hidden mutation
END

TASK 5
BEGIN
  CONSIDER: count exits after edit, reject invalid state
END
```

## 🔗 Resources

- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python tutorial: More Control Flow Tools](https://docs.python.org/3.14/tutorial/controlflow.html)
- [Official Python documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [pygame-ce documentation: event](https://pyga.me/docs/ref/event.html)

## 🧭 Takeaways

- Editor commands are tool input and should be parsed carefully.
- Small command functions make invalid edits easier to reject.
- Returning new level data supports undo and deterministic tests.
- Preview, command parsing, validation, and saving should remain separate.
