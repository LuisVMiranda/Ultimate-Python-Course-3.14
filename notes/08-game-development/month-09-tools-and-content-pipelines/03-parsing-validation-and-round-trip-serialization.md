# Parsing Validation And Round-Trip Serialization

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain parsing, validation, serialization, and round-trip testing.
- Convert a level object into JSON-safe data.
- Load JSON back into a validated level object.
- Protect tools from oversized or malformed level files.

## 🧠 Layman Explanation

Parsing is reading content into Python. Serialization is saving Python data back into a file format. A round trip means the data can go out and come back in without changing meaning.

> Key mental model: if save and load disagree, the editor cannot be trusted.

## 🌍 Why This Matters

Game tools often create bugs that players never see directly: missing metadata, broken coordinates, accidental type changes, or files that grow too large. Round-trip checks catch these problems early. They also give designers confidence that saving a level will not silently destroy their work.

## 📚 Concept Walkthrough

| Term | Plain Meaning | Level Editor Example |
|---|---|---|
| Parse | Read external data | JSON dictionary becomes `LevelData` |
| Validate | Check rules before trust | Exactly one player and known tile symbols |
| Serialize | Save Python data | `LevelData` becomes a JSON dictionary |
| Round trip | Save then load | Reloaded level equals original level |

## 💻 Code Example

```python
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
```

The size check is intentionally small for the lesson. Real projects choose limits based on expected content, memory budgets, and tool needs.

## ⚠️ Common Mistakes

- Loading JSON and assuming the shape is correct.
- Forgetting that JSON arrays come back as Python lists, not tuples.
- Saving multiple unrelated JSON objects into one file with repeated `dump()` calls.
- Letting the editor load very large files without a beginner-safe size limit.
- Accepting unknown schema versions as if they were current.

## 💡 Reminder

Every saved format needs a version, a validator, and a round-trip test.

## 🧼 Clean-Code Lens

- Keep serialization functions separate from file path handling.
- Validate after parsing and before saving.
- Convert data types intentionally at the boundary.
- Raise clear tool-facing errors instead of letting low-level exceptions leak.

## 🧪 Practice Tasks

1. Add an optional `difficulty` field with accepted values `easy`, `normal`, and `hard`.
2. Change the byte limit and explain the tradeoff.
3. Add a check that level rows are no wider than 40 characters.
4. Write a round-trip checklist for a designer-created level.
5. Explain why `schema_version` matters when the editor changes later.

## ✅ Knowledge Check

1. What does round-trip serialization prove?
2. Why does the loader catch `JSONDecodeError`?
3. Why should JSON shape be checked before creating `LevelData`?
4. What security problem can an unlimited file size create?
5. Why does the example call `validate_level()` before saving?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: field default, allowed choices, validation branch
END

TASK 2
BEGIN
  CONSIDER: expected level size, memory, beginner feedback
END

TASK 3
BEGIN
  CONSIDER: width check, readable error, test case
END

TASK 4
BEGIN
  CONSIDER: save, load, compare, preview, fix errors
END

TASK 5
BEGIN
  CONSIDER: migrations, old files, explicit compatibility
END
```

## 🔗 Resources

- [Official Python documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Official Python tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Official Python documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Parsing reads data; serialization writes data; validation decides whether data is trustworthy.
- JSON loaders still need shape checks and size boundaries.
- Round trips protect designers from silent save/load damage.
- Schema versions make future editor changes safer.
