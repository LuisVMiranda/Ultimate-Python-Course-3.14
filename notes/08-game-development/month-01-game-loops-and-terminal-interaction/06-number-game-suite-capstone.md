# Number Game Suite Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine parsing, randomness, game state, scoring, rendering, and tests.
- Build a terminal number game suite with more than one mode.
- Keep interactive code separate from deterministic rule code.
- Present the project as portfolio evidence without overstating its scope.

## 🧠 Layman Explanation

The capstone is a small arcade cabinet for number games. It does not need graphics to teach real game architecture. It needs clear modes, fair rules, safe input, useful feedback, and tests that prove the rules work.

Think of the terminal as the controller and screen. The game engine should still be plain Python functions that can be tested without a player typing into the console.

> Key mental model: a polished beginner game is not large; it is small code with clean boundaries.

## 🌍 Why This Matters

A number game suite is a realistic first portfolio project because it shows architecture instead of only syntax. A reviewer can see whether the learner understands state, input boundaries, deterministic tests, and user-friendly terminal flow.

| Capstone Part | Professional Signal |
|---|---|
| Mode configuration | Learner can model variants without copy-paste games |
| Parser | Learner validates user input safely |
| Rule engine | Learner separates decisions from I/O |
| Renderer | Learner communicates feedback clearly |
| Tests | Learner proves edge cases and outcomes |
| README notes | Learner explains scope and limits |

This project is a learning game, not gambling software, not a security random-number tool, and not a data-collection app. It should not ask for personal information.

## 📚 Concept Walkthrough

The suite has two modes:

| Mode | Range | Attempts | Scoring Idea |
|---|---:|---:|---|
| `classic` | 1-20 | 6 | Friendly starter challenge |
| `challenge` | 1-50 | 5 | Larger range, fewer attempts |

The same engine can run both modes because mode settings are data. That is a strong design habit for later games with difficulty levels, maps, or rulesets.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import random
import unittest
from dataclasses import dataclass
from enum import Enum


class CommandKind(Enum):
    GUESS = "guess"
    HELP = "help"
    QUIT = "quit"
    INVALID = "invalid"


@dataclass(frozen=True)
class GameMode:
    name: str
    low: int
    high: int
    max_attempts: int


@dataclass(frozen=True)
class PlayerCommand:
    kind: CommandKind
    value: int | None = None
    message: str = ""


@dataclass(frozen=True)
class GameState:
    mode: GameMode
    secret: int
    attempts_used: int = 0
    finished: bool = False
    won: bool = False
    feedback: str = "Make a guess."
    score: int = 0


MODES: dict[str, GameMode] = {
    "classic": GameMode("classic", low=1, high=20, max_attempts=6),
    "challenge": GameMode("challenge", low=1, high=50, max_attempts=5),
}


def parse_command(text: str, mode: GameMode) -> PlayerCommand:
    cleaned = text.strip().lower()
    if cleaned in {"q", "quit", "exit"}:
        return PlayerCommand(CommandKind.QUIT, message="Thanks for playing.")
    if cleaned in {"h", "help", "?"}:
        return PlayerCommand(
            CommandKind.HELP,
            message=f"Guess {mode.low}-{mode.high}. Attempts: {mode.max_attempts}. Type quit to stop.",
        )
    try:
        guess = int(cleaned)
    except ValueError:
        return PlayerCommand(CommandKind.INVALID, message="Type a whole-number guess, help, or quit.")
    if not mode.low <= guess <= mode.high:
        return PlayerCommand(CommandKind.INVALID, message=f"Guess must be between {mode.low} and {mode.high}.")
    return PlayerCommand(CommandKind.GUESS, value=guess)


def start_game(mode: GameMode, rng: random.Random) -> GameState:
    return GameState(mode=mode, secret=rng.randint(mode.low, mode.high))


def calculate_score(mode: GameMode, attempts_used: int, won: bool) -> int:
    if not won:
        return 0
    remaining = mode.max_attempts - attempts_used
    range_bonus = mode.high - mode.low
    return 100 + (remaining * 20) + range_bonus


def apply_command(state: GameState, command: PlayerCommand) -> GameState:
    if state.finished:
        return state
    if command.kind is CommandKind.QUIT:
        return GameState(state.mode, state.secret, state.attempts_used, True, False, command.message, state.score)
    if command.kind in {CommandKind.HELP, CommandKind.INVALID}:
        return GameState(state.mode, state.secret, state.attempts_used, False, False, command.message, state.score)
    if command.value is None:
        return GameState(state.mode, state.secret, state.attempts_used, False, False, "Missing guess.", state.score)

    attempts = state.attempts_used + 1
    if command.value == state.secret:
        score = calculate_score(state.mode, attempts, won=True)
        return GameState(state.mode, state.secret, attempts, True, True, "Correct. You win.", score)
    if attempts >= state.mode.max_attempts:
        return GameState(state.mode, state.secret, attempts, True, False, f"Game over. Secret was {state.secret}.", 0)

    hint = "Too low." if command.value < state.secret else "Too high."
    remaining = state.mode.max_attempts - attempts
    return GameState(state.mode, state.secret, attempts, False, False, f"{hint} {remaining} attempts left.", state.score)


def render(state: GameState) -> str:
    result = f"[{state.mode.name}] {state.feedback} Score: {state.score}"
    if state.finished:
        return f"{result} Final attempts: {state.attempts_used}"
    return result


def run_terminal_game(mode: GameMode, rng: random.Random) -> None:
    state = start_game(mode, rng)
    print(render(state))
    while not state.finished:
        command = parse_command(input("> "), mode)
        state = apply_command(state, command)
        print(render(state))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Play a small terminal number game.")
    parser.add_argument("--mode", choices=sorted(MODES), default="classic")
    parser.add_argument("--seed", type=int, default=None, help="Optional debug seed for repeatable local play.")
    return parser


class NumberGameSuiteTests(unittest.TestCase):
    def test_invalid_input_does_not_cost_attempt(self) -> None:
        state = GameState(mode=MODES["classic"], secret=10)
        command = parse_command("banana", MODES["classic"])
        updated = apply_command(state, command)
        self.assertEqual(updated.attempts_used, 0)
        self.assertFalse(updated.finished)

    def test_correct_guess_finishes_with_score(self) -> None:
        state = GameState(mode=MODES["classic"], secret=10)
        updated = apply_command(state, PlayerCommand(CommandKind.GUESS, value=10))
        self.assertTrue(updated.won)
        self.assertTrue(updated.finished)
        self.assertGreater(updated.score, 0)

    def test_limited_attempts_can_lose(self) -> None:
        mode = GameMode("tiny", low=1, high=3, max_attempts=2)
        state = GameState(mode=mode, secret=3)
        state = apply_command(state, PlayerCommand(CommandKind.GUESS, value=1))
        state = apply_command(state, PlayerCommand(CommandKind.GUESS, value=2))
        self.assertFalse(state.won)
        self.assertTrue(state.finished)


if __name__ == "__main__":
    parser = build_parser()
    args = parser.parse_args()
    selected_mode = MODES[args.mode]
    run_terminal_game(selected_mode, random.Random(args.seed))
```

For automated verification, tests can import the functions and avoid `run_terminal_game()`. The interactive loop is intentionally thin: parse, apply, render, repeat.

## ⚠️ Common Mistakes

- Duplicating the whole game for each difficulty mode.
- Letting invalid text reduce the attempt counter by accident.
- Using a debug seed and forgetting that normal play should not always use the same seed.
- Hiding rule logic inside `input()` and `print()` calls.
- Asking for player names or storing personal data when the game does not need it.

## 💡 Reminder

The capstone should be small enough to understand and structured enough to review.

## 🧼 Clean-Code Lens

- Keep modes as data.
- Keep the terminal loop thin.
- Use one parser, one update function, and one renderer.
- Write tests for invalid input, win, lose, quit, and scoring paths.
- Document the scope honestly in the project README.

## 🧪 Practice Tasks

1. Add an `easy` mode with a smaller range and more attempts.
2. Add a test proving `quit` finishes the game without marking it as won.
3. Add a renderer line that shows remaining attempts while the game is active.
4. Write a short README section explaining how to run the game and tests.
5. Refactor the code into `commands.py`, `engine.py`, `rendering.py`, and `cli.py` as an optional stretch.

## ✅ Knowledge Check

1. Why are game modes stored as data instead of separate copied programs?
2. Which function owns terminal input?
3. Which function owns the game-state update?
4. Why does invalid input not cost an attempt in this design?
5. What should a learner say when presenting this capstone in a portfolio?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: configuration, less duplication, reusable engine
END

CHECK 2
BEGIN
  LOOK AT: run_terminal_game, input boundary
END

CHECK 3
BEGIN
  LOOK AT: apply_command, GameState
END

CHECK 4
BEGIN
  CONSIDER: parser boundary, fairness, attempts only on accepted guesses
END

CHECK 5
BEGIN
  CONSIDER: terminal game, tested rules, clean boundaries, not security or gambling software
END
```

## 🔗 Resources

- [Official Python 3.14 argparse documentation](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 random documentation](https://docs.python.org/3.14/library/random.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- The capstone combines all Month 01 boundaries into one playable project.
- A thin terminal loop makes the game easier to test and refactor later.
- Small games can still teach professional architecture when state, commands, randomness, and rendering are separated.
