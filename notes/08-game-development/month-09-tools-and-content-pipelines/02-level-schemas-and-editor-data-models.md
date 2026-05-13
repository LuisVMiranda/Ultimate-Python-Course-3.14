# Level Schemas And Editor Data Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a schema as a promise about data shape.
- Model a level with dimensions, tiles, player start, exits, and collectibles.
- Parse a text grid into structured Python objects.
- Keep editor data independent from rendering details.

## 🧠 Layman Explanation

A schema is like a form with rules. If the form says "level name, width, height, rows, one player, at least one exit," then every saved level must follow that shape. The editor can be friendly, but the saved data must be strict.

> Key mental model: a schema tells every tool what a valid level means.

## 🌍 Why This Matters

In real game work, the renderer, editor, tests, and gameplay loop may all touch the same content. If they disagree about the meaning of `P`, `E`, or `*`, bugs appear in strange places. A shared data model gives everyone the same contract and keeps graphical details out of editing logic.

## 📚 Concept Walkthrough

| Schema Field | Meaning | Validation Question |
|---|---|---|
| `name` | Stable level identifier | Is it readable and non-empty? |
| `width` and `height` | Grid dimensions | Do all rows match? |
| `player_start` | Where the player begins | Is there exactly one? |
| `exits` | Goal tiles | Is there at least one? |
| `collectibles` | Optional pickups | Are positions inside the grid? |

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class Point:
    row: int
    column: int


@dataclass(frozen=True)
class LevelData:
    name: str
    rows: tuple[str, ...]
    player_start: Point
    exits: tuple[Point, ...]
    collectibles: tuple[Point, ...]

    @property
    def width(self) -> int:
        return len(self.rows[0])

    @property
    def height(self) -> int:
        return len(self.rows)


def find_tiles(rows: tuple[str, ...], symbol: str) -> tuple[Point, ...]:
    found: list[Point] = []
    for row_index, row in enumerate(rows):
        for column_index, tile in enumerate(row):
            if tile == symbol:
                found.append(Point(row_index, column_index))
    return tuple(found)


def parse_level(name: str, rows: tuple[str, ...]) -> LevelData:
    player_starts = find_tiles(rows, "P")
    exits = find_tiles(rows, "E")
    collectibles = find_tiles(rows, "*")

    if len(player_starts) != 1:
        raise ValueError("level requires exactly one player start")
    if not exits:
        raise ValueError("level requires at least one exit")

    return LevelData(
        name=name.strip(),
        rows=rows,
        player_start=player_starts[0],
        exits=exits,
        collectibles=collectibles,
    )


level = parse_level(
    "training-yard",
    (
        "#####",
        "#P.*#",
        "#..E#",
        "#####",
    ),
)

print(level.name, level.width, level.height, level.player_start)
```

This parser still expects already-normalized rows. The next lesson adds stronger validation and JSON serialization.

## ⚠️ Common Mistakes

- Treating a schema as documentation only, instead of enforcing it in code.
- Saving screen pixel positions when the editor really needs grid positions.
- Letting `name` be blank or full of path-like text.
- Returning dictionaries everywhere when a dataclass would make intent clearer.
- Parsing tiles inside the render loop every frame.

## 💡 Reminder

Editor data should describe the level, not how the current screen happens to draw it.

## 🧼 Clean-Code Lens

- Use small value objects for coordinates.
- Give derived values, such as width and height, one obvious source.
- Raise clear errors when required schema fields are missing.
- Keep parsing separate from preview drawing.

## 🧪 Practice Tasks

1. Add a `hazards` field that stores `!` tile positions.
2. Reject blank level names before creating `LevelData`.
3. Explain why `Point(row, column)` is clearer than a two-item tuple.
4. Add a `goal_count` property that returns the number of exits.
5. Sketch how a renderer could use `rows` without modifying them.

## ✅ Knowledge Check

1. What does a schema promise to the rest of the game?
2. Why does the parser require exactly one player start?
3. Why are grid coordinates better than pixel coordinates for editor data?
4. What problem can appear if parsing happens every frame?
5. Which part of `LevelData` is derived instead of stored separately?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: find_tiles, hazard symbol, tuple of Points
END

TASK 2
BEGIN
  CONSIDER: strip, empty string, ValueError
END

TASK 3
BEGIN
  CONSIDER: named fields, row-column order, readability
END

TASK 4
BEGIN
  CONSIDER: len(exits), read-only property
END

TASK 5
BEGIN
  CONSIDER: read rows, choose colors, no mutation
END
```

## 🔗 Resources

- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python tutorial: Classes](https://docs.python.org/3.14/tutorial/classes.html)
- [Official Python documentation: Built-in Exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [pygame-ce documentation: Rect](https://pyga.me/docs/ref/rect.html)

## 🧭 Takeaways

- A schema is a working contract, not just a note in a README.
- Dataclasses make level data easier to read, compare, and test.
- Editor models should use stable game concepts such as rows, columns, and tiles.
- Good tools reject impossible content early.
