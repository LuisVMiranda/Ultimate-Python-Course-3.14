# Movement Commands and Player State

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Turn text commands into movement directions.
- Update player position without using hidden global state.
- Keep command parsing separate from movement rules.
- Give clear feedback when a command is unknown.

## 🧠 Layman Explanation

A movement command is like a request: "move north," "go east," or "step left." The game should not blindly obey every request. It should first clean the text, check whether the command is known, and then ask the movement rules what the next position would be.

The player's state is the game's memory of where the player is and what message should be shown next.

> Key mental model: commands ask for movement, but game rules decide whether movement happens.

## 🌍 Why This Matters

Professional games separate input from rules. Keyboard input, controller buttons, touch gestures, and network messages can all request the same movement. If the rules are separate, the game can be tested without a keyboard.

| Layer | Responsibility | Example |
|---|---|---|
| Input | Read raw text or button presses | `" W "` |
| Parser | Normalize and classify input | `"north"` |
| Update logic | Calculate next state | Player row decreases |
| Renderer | Show the result | `"You move north."` |

This separation keeps the code flexible. A future graphical version can reuse movement rules while replacing terminal input.

## 📚 Concept Walkthrough

A direction can be represented as a row and column delta. North changes the row by `-1`. South changes the row by `1`. West changes the column by `-1`. East changes the column by `1`.

| Command | Row Delta | Column Delta |
|---|---:|---:|
| `north` | `-1` | `0` |
| `south` | `1` | `0` |
| `west` | `0` | `-1` |
| `east` | `0` | `1` |

Keep aliases small at first. Accepting too many inputs can make beginner code harder to inspect.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Point:
    row: int
    column: int


@dataclass(frozen=True)
class GameState:
    player: Point
    message: str = "Choose north, south, east, west, or quit."
    finished: bool = False


DIRECTIONS: dict[str, Point] = {
    "north": Point(-1, 0),
    "south": Point(1, 0),
    "west": Point(0, -1),
    "east": Point(0, 1),
}

ALIASES: dict[str, str] = {
    "n": "north",
    "s": "south",
    "w": "west",
    "e": "east",
}


def normalize_command(text: str) -> str:
    return " ".join(text.strip().lower().split())


def parse_direction(command_text: str) -> str | None:
    command = normalize_command(command_text)
    return ALIASES.get(command, command) if command in DIRECTIONS or command in ALIASES else None


def add_points(left: Point, right: Point) -> Point:
    return Point(left.row + right.row, left.column + right.column)


def apply_command(state: GameState, command_text: str) -> GameState:
    command = normalize_command(command_text)
    if command in {"quit", "exit"}:
        return replace(state, finished=True, message="You leave the grid.")

    direction = parse_direction(command)
    if direction is None:
        return replace(state, message="Unknown command. Try north, south, east, or west.")

    next_position = add_points(state.player, DIRECTIONS[direction])
    return GameState(player=next_position, message=f"You move {direction}.")


if __name__ == "__main__":
    state = GameState(player=Point(2, 2))
    for command in ["north", "E", "jump", "quit"]:
        state = apply_command(state, command)
        print(f"{state.player.row},{state.player.column}: {state.message}")
        if state.finished:
            break
```

This example does not check walls yet. It focuses only on parsing movement and creating the next state.

## ⚠️ Common Mistakes

- Reading `input()` inside the movement function.
- Updating a global `player_row` and `player_column` from many places.
- Accepting unknown commands as movement.
- Forgetting to normalize uppercase input and extra spaces.
- Mixing movement math with rendering text too early.

## 💡 Reminder

Make movement rules testable before putting them inside an interactive loop.

## 🧼 Clean-Code Lens

- Keep command text cleanup in one function.
- Use a direction table instead of repeating similar branches.
- Store player position in a state object.
- Return a new state after each command.
- Treat `quit` as a command with a clear final state.

## 🧪 Practice Tasks

1. Add aliases for `up`, `down`, `left`, and `right`.
2. Add a `wait` command that keeps the player in place.
3. Write a scripted command list that moves the player in a square.
4. Explain why `parse_direction()` returns `None` for unknown commands.
5. Add a message that includes the player's new row and column.

## ✅ Knowledge Check

1. What does a direction delta describe?
2. Why should `input()` stay outside `apply_command()`?
3. Which function normalizes raw command text?
4. What happens when the player types `jump`?
5. Why is a direction table easier to extend than many repeated branches?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: row change, column change, requested move
END

CHECK 2
BEGIN
  CONSIDER: tests, reusable logic, thin input loop
END

CHECK 3
BEGIN
  LOOK AT: normalize_command
END

CHECK 4
BEGIN
  LOOK AT: parse_direction, None, unknown command message
END

CHECK 5
BEGIN
  CONSIDER: data table, fewer branches, shared movement math
END
```

## 🔗 Resources

- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 built-in types: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [Official Python 3.14 tutorial: dictionaries](https://docs.python.org/3.14/tutorial/datastructures.html#dictionaries)

## 🧭 Takeaways

- Movement commands should be cleaned and classified before rules run.
- Player state should be explicit and easy to test.
- A direction table makes movement code small, readable, and flexible.
