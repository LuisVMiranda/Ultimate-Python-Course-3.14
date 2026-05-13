# Rendering Grid Feedback and Level Data

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Render a grid from level data and game state.
- Show player feedback without hiding game rules in print statements.
- Keep level text readable and validated.
- Explain why simple terminal rendering should avoid unnecessary work in larger games.

## 🧠 Layman Explanation

Rendering means showing the current game state to the player. In a terminal grid game, rendering can be as simple as building lines of text. The important detail is that the renderer should look at state and level data; it should not decide movement rules.

Think of rendering as a scoreboard and map display. It reports what happened. It should not secretly change the game.

> Key mental model: rendering describes the world, while update logic changes the world.

## 🌍 Why This Matters

Clear feedback helps players trust the game. If a wall blocks movement, the player should see that they stayed in place and understand why. If the player reaches a goal, the display should make progress obvious.

| Rendering Need | Good Habit | Risk If Ignored |
|---|---|---|
| Player position | Overlay player on terrain | Player appears in two places |
| Feedback message | Store message in state | Print order becomes confusing |
| Level data | Keep source map readable | Bugs hide in hard-coded indexes |
| Larger grids | Build only needed output | Slow redraw habits later |

This lesson still redraws the full terminal grid because the maps are tiny. The professional habit is knowing where rendering work belongs.

## 📚 Concept Walkthrough

Use level data for static terrain and game state for moving pieces. The renderer can overlay dynamic symbols on top of terrain.

| Data Source | Owns | Example |
|---|---|---|
| Level | Walls, floors, goals | `#`, `.`, `G` |
| State | Player position and message | `Point(1, 2)` |
| Renderer | Display composition | `P` printed over floor |

Avoid editing the level text every time the player moves. If the player symbol is baked into the map, moving requires removing it from the old cell and adding it to the new cell. Overlaying is simpler and safer.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


WALL = "#"
FLOOR = "."
GOAL = "G"
PLAYER = "P"


@dataclass(frozen=True)
class Point:
    row: int
    column: int


@dataclass(frozen=True)
class Level:
    tiles: tuple[str, ...]
    title: str


@dataclass(frozen=True)
class GameState:
    player: Point
    message: str
    won: bool = False


def render(level: Level, state: GameState) -> str:
    rendered_rows: list[str] = []
    for row_index, row in enumerate(level.tiles):
        cells: list[str] = []
        for column_index, tile in enumerate(row):
            if state.player == Point(row_index, column_index):
                cells.append(PLAYER)
            else:
                cells.append(tile)
        rendered_rows.append("".join(cells))

    status = "won" if state.won else "playing"
    return (
        f"== {level.title} ==\n"
        f"{'\n'.join(rendered_rows)}\n"
        f"Status: {status}\n"
        f"{state.message}"
    )


if __name__ == "__main__":
    level = Level(
        title="Training Room",
        tiles=(
            "#####",
            "#...#",
            "#.G.#",
            "#####",
        ),
    )
    state = GameState(player=Point(1, 2), message="You are standing on open floor.")
    print(render(level, state))
```

The renderer builds a string and returns it. That makes it easy to test the output or print it later.

## ⚠️ Common Mistakes

- Changing game state inside the render function.
- Printing directly from every rule function.
- Keeping the player symbol permanently inside the terrain map.
- Hiding collision decisions inside display code.
- Rebuilding expensive graphics every frame before measuring a real performance problem.

## 💡 Reminder

The renderer should answer, "What should the player see now?"

## 🧼 Clean-Code Lens

- Return rendered text instead of printing inside the renderer.
- Keep feedback messages in state.
- Overlay moving entities on top of static terrain.
- Keep level source data easy to read.
- Mention performance honestly without optimizing tiny examples too early.

## 🧪 Practice Tasks

1. Change the player symbol from `P` to `@`.
2. Add a line that shows the player's row and column.
3. Add a `moves` count to `GameState` and render it.
4. Write a test-like check that the rendered string contains the level title.
5. Explain why the renderer should not decide whether movement is blocked.

## ✅ Knowledge Check

1. What is rendering in a terminal grid game?
2. Why does the renderer overlay the player instead of modifying level tiles?
3. Where should the feedback message live?
4. Why does `render()` return a string?
5. What kind of future problem can unnecessary redraw work create?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: display, current state, player-facing text
END

CHECK 2
BEGIN
  CONSIDER: static terrain, moving entity, simpler state
END

CHECK 3
BEGIN
  LOOK AT: GameState.message
END

CHECK 4
BEGIN
  CONSIDER: tests, flexible printing, separation of concerns
END

CHECK 5
BEGIN
  WATCH: larger maps, repeated work, frame timing
END
```

## 🔗 Resources

- [Official Python 3.14 tutorial: input and output](https://docs.python.org/3.14/tutorial/inputoutput.html)
- [Official Python 3.14 built-in types: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Rendering should display state, not change rules.
- Overlaying the player keeps static level data stable.
- Returning strings makes terminal rendering easier to test and reuse.
