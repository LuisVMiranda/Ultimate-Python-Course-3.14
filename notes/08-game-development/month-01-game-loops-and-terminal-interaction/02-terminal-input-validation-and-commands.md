# Terminal Input Validation and Commands

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Validate terminal input before using it in game rules.
- Convert raw text into clear command objects.
- Handle quit, help, invalid, and numeric guess commands.
- Avoid crashes caused by unexpected player input.

## 🧠 Layman Explanation

Terminal input is like a note passed from the player to the game. Some notes are useful, some are misspelled, and some ask the game to quit. The game should read the note carefully before acting on it.

If the game expects a number and the player types `banana`, the program should not crash. It should turn that text into an invalid command and render a helpful message.

> Key mental model: raw input is not a game action until your code validates it.

## 🌍 Why This Matters

User input is a safety and reliability boundary. Games feel better when they respond clearly to mistakes. Professional software also treats input carefully because bad input can cause crashes, data corruption, or security problems.

| Player Text | Parsed Command | Game Response |
|---|---|---|
| `17` | Guess command | Compare with the secret number |
| `quit` | Quit command | End the loop cleanly |
| `help` | Help command | Show available commands |
| `999` | Invalid command | Explain the allowed range |
| `banana` | Invalid command | Ask for a number or command |

Validation is not about blaming the player. It is about protecting the game from assumptions.

## 📚 Concept Walkthrough

A good terminal parser answers three questions:

| Question | Example |
|---|---|
| Is this a known word command? | `quit`, `q`, `help`, `h` |
| If it should be a number, can it become an integer? | `int("42")` works, `int("cat")` fails |
| Is the number allowed by the current rules? | A 1-100 game rejects 0 and 101 |

The parser should return a structured command instead of forcing the rest of the game to inspect raw strings.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class CommandKind(Enum):
    GUESS = "guess"
    QUIT = "quit"
    HELP = "help"
    INVALID = "invalid"


@dataclass(frozen=True)
class PlayerCommand:
    kind: CommandKind
    value: int | None = None
    message: str = ""


@dataclass(frozen=True)
class GuessRange:
    low: int
    high: int


def parse_player_text(text: str, allowed: GuessRange) -> PlayerCommand:
    cleaned = text.strip().lower()
    if cleaned in {"quit", "q", "exit"}:
        return PlayerCommand(CommandKind.QUIT, message="Goodbye.")
    if cleaned in {"help", "h", "?"}:
        return PlayerCommand(CommandKind.HELP, message=f"Enter a number from {allowed.low} to {allowed.high}, or quit.")
    if cleaned == "":
        return PlayerCommand(CommandKind.INVALID, message="Please type a guess or command.")

    try:
        guess = int(cleaned)
    except ValueError:
        return PlayerCommand(CommandKind.INVALID, message="That is not a whole number.")

    if not allowed.low <= guess <= allowed.high:
        return PlayerCommand(CommandKind.INVALID, message=f"Guess must be between {allowed.low} and {allowed.high}.")

    return PlayerCommand(CommandKind.GUESS, value=guess)


def describe_command(command: PlayerCommand) -> str:
    if command.kind is CommandKind.GUESS:
        return f"Accepted guess: {command.value}"
    return command.message


if __name__ == "__main__":
    game_range = GuessRange(low=1, high=10)
    samples = ["help", "7", "banana", "99", "quit"]
    for sample in samples:
        command = parse_player_text(sample, game_range)
        print(f"{sample!r} -> {command.kind.value}: {describe_command(command)}")
```

The parser does not compare the guess to the secret number. It only decides whether the player's text is a valid command. This keeps input handling separate from game rules.

## ⚠️ Common Mistakes

- Calling `int(input_text)` without handling `ValueError`.
- Accepting every number even when the game has a range.
- Treating `quit`, `q`, and `exit` inconsistently.
- Letting invalid input consume an attempt before the rules say it should.
- Hiding command parsing inside the same function that checks win conditions.

## 💡 Reminder

Parse once near the edge of the program, then pass clean command data into the game.

## 🧼 Clean-Code Lens

- Normalize text with `strip()` and `lower()`.
- Return a command object with a kind and optional value.
- Keep error messages specific but friendly.
- Decide whether invalid input costs a turn, and document that rule.
- Treat terminal input as untrusted user input.

## 🧪 Practice Tasks

1. Add a `restart` command kind.
2. Make the parser accept `rules` as another help command.
3. Add tests for blank input and out-of-range guesses.
4. Explain why the parser should not know the secret number.
5. Decide whether invalid input should cost a turn in your own game.

## ✅ Knowledge Check

1. Why should raw terminal text be validated before game rules use it?
2. What does `strip().lower()` help with?
3. Why is `ValueError` expected when parsing player input?
4. Which command kind should `999` return in a 1-10 game?
5. Why is a command object better than passing raw strings everywhere?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: crashes, assumptions, safety boundary
END

CHECK 2
BEGIN
  CONSIDER: whitespace, capitalization, command aliases
END

CHECK 3
BEGIN
  WATCH: nonnumeric input, int conversion, graceful response
END

CHECK 4
BEGIN
  CONSIDER: allowed range, INVALID, message
END

CHECK 5
BEGIN
  CONSIDER: structure, explicit kind, less repeated parsing
END
```

## 🔗 Resources

- [Official Python 3.14 tutorial: errors and exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Official Python 3.14 enum documentation](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Terminal input is a program boundary and must be checked.
- A parser should turn messy text into clear commands.
- Invalid input should produce controlled feedback, not a crash.
