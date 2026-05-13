# Content Pipeline Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a game content pipeline in everyday language.
- Separate source content, generated content, and runtime content.
- Represent a tiny level draft with explicit metadata.
- Identify why editor tools need validation even when they are local.

## 🧠 Layman Explanation

A content pipeline is the route from "what the designer typed" to "what the game can play." In a small Python game, that might be a text grid that becomes a validated level object. In a professional studio, the same idea can involve art files, audio files, localization text, level layouts, build steps, and automated checks.

> Key mental model: a pipeline is a trusted path, not a pile of files.

## 🌍 Why This Matters

Games become hard to improve when every level is hidden inside code. Designers need to change content without rewriting game logic, and programmers need a way to prove that content is valid before it reaches players. Even solo developers benefit from this discipline because it prevents broken levels, missing starts, impossible exits, and accidental writes to the wrong folder.

## 📚 Concept Walkthrough

| Pipeline Stage | Plain Meaning | Game Example |
|---|---|---|
| Source content | Human-editable material | Text grid, JSON draft, sprite sheet notes |
| Validation | Checks before trust | Width, height, allowed symbols, one player |
| Generated content | Clean output for the game | Normalized JSON level file |
| Runtime content | Data used while playing | `LevelDraft` loaded into game state |

## 💻 Code Example

```python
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
```

The code is not a full editor yet. It creates a small boundary: source rows must pass checks before the rest of the game treats them as valid.

## ⚠️ Common Mistakes

- Putting level data directly inside movement code.
- Calling a file "local" and then skipping validation.
- Letting each tool invent a different meaning for the same tile symbol.
- Saving generated files without a clear folder boundary.
- Rebuilding the whole project every time one small level changes.

## 💡 Reminder

Before you build tools, decide which data is allowed to enter the game.

## 🧼 Clean-Code Lens

- Keep content data separate from game logic.
- Use constants for shared symbols.
- Return a list of validation problems instead of crashing on the first issue.
- Keep the validator pure so it is easy to test.

## 🧪 Practice Tasks

1. Add a water tile symbol and explain whether the player can walk on it.
2. Add a maximum width rule for beginner-friendly levels.
3. Write a short pipeline checklist for a new level.
4. Explain why the validator returns all problems instead of only the first.
5. Identify which part of the code is source content and which part is validation logic.

## ✅ Knowledge Check

1. What is the difference between source content and runtime content?
2. Why should a local level file still be validated?
3. What does a fixed row width protect against?
4. Why is a set useful for allowed tile symbols?
5. Which function should a future editor call before saving a level?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: tile symbol, movement rule, validation update
END

TASK 2
BEGIN
  CONSIDER: width limit, error message, beginner readability
END

TASK 3
BEGIN
  CONSIDER: draft, validate, preview, save, reload
END

TASK 4
BEGIN
  CONSIDER: better feedback, fewer edit cycles, designer workflow
END

TASK 5
BEGIN
  CONSIDER: LevelDraft rows, validate_source_rows, boundary
END
```

## 🔗 Resources

- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python documentation: data structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [pygame-ce documentation: Surface](https://pyga.me/docs/ref/surface.html)
- [pygame-ce documentation: Rect](https://pyga.me/docs/ref/rect.html)

## 🧭 Takeaways

- A content pipeline turns editable material into trusted game data.
- Validation belongs at the boundary before runtime logic depends on content.
- Small, pure checks make tool behavior easier to test and improve.
- A level editor is only useful if it protects the project from broken content.
