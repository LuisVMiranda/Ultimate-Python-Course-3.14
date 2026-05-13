# Game Loop Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a game loop in everyday language.
- Split a tiny game into input, update, render, and exit decisions.
- Keep game rules separate from terminal printing.
- Identify loop mistakes that make games hard to test.

## 🧠 Layman Explanation

A game loop is the repeated heartbeat of a game. Each beat asks, "What did the player do?", "What changed?", "What should the player see now?", and "Should the game continue?"

In a terminal number game, the loop might read a guess, compare it to a secret number, print feedback, and stop when the player wins or runs out of turns.

> Key mental model: a game loop is not magic; it is a repeated checklist for input, update, render, and exit.

## 🌍 Why This Matters

Every game, from a command-line guessing game to a large 3D project, needs a reliable way to move forward. The exact tools change, but the architecture stays familiar.

| Loop Part | Plain Meaning | Terminal Example |
|---|---|---|
| Input | What the player asked for | A typed guess like `42` |
| Update | How the world changes | Attempts increase, win state changes |
| Render | What the player sees | `Too low`, `Too high`, or `You won` |
| Exit | Whether the loop stops | Player wins, quits, or reaches the limit |

Professional game code separates these concerns because mixed code becomes difficult to test. If the win rule is hidden inside `input()` and `print()` calls, a test has to pretend to be a player. If the win rule is a plain function, tests can call it directly.

## 📚 Concept Walkthrough

The first version of a game loop does not need graphics. It needs clean boundaries.

| Boundary | Better Habit | Risky Habit |
|---|---|---|
| Player input | Parse text into a clear value | Trust raw text everywhere |
| Rule update | Use a small function | Change global variables from many places |
| Rendering | Return display text | Print from deep rule functions |
| Stop condition | Store it in state | Scatter `break` decisions everywhere |

The code below models one turn of a guessing game without reading from the keyboard. That makes the logic easy to test before a full loop exists.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RoundState:
    secret: int
    attempts: int
    won: bool = False
    last_feedback: str = "Make your first guess."


def apply_guess(state: RoundState, guess: int) -> RoundState:
    if state.won:
        return state

    attempts = state.attempts + 1
    if guess == state.secret:
        return RoundState(state.secret, attempts, True, "Correct.")
    if guess < state.secret:
        return RoundState(state.secret, attempts, False, "Too low.")
    return RoundState(state.secret, attempts, False, "Too high.")


def render_status(state: RoundState) -> str:
    status = f"{state.last_feedback} Attempts: {state.attempts}"
    if state.won:
        return f"{status} You won!"
    return status


def play_scripted_round(secret: int, guesses: list[int]) -> list[str]:
    state = RoundState(secret=secret, attempts=0)
    screens: list[str] = [render_status(state)]

    for guess in guesses:
        state = apply_guess(state, guess)
        screens.append(render_status(state))
        if state.won:
            break

    return screens


if __name__ == "__main__":
    for line in play_scripted_round(secret=7, guesses=[3, 9, 7]):
        print(line)
```

This is not the full game yet. It is the rule engine and renderer in miniature. Later, a terminal loop can collect guesses and pass them into these functions.

## ⚠️ Common Mistakes

- Writing one giant `while True` block that reads, calculates, prints, and exits all in one place.
- Updating state before validating the player's input.
- Forgetting a clear exit condition.
- Using global variables for the secret number, attempts, and win state.
- Printing inside functions that should only calculate results.

## 💡 Reminder

Treat the loop as a coordinator. The loop asks small functions to do work; it should not become the whole game.

## 🧼 Clean-Code Lens

- Keep rule functions free of `input()` and `print()`.
- Store related values in a small data structure.
- Return new state instead of mutating hidden global state.
- Give feedback as data first, then render it for the terminal.
- Stop the loop as soon as the game reaches a finished state.

## 🧪 Practice Tasks

1. Add a maximum-attempts field to the state model.
2. Change `render_status()` so it shows remaining attempts.
3. Add a scripted run where the player never guesses correctly.
4. Explain which function owns the update step and which owns the render step.
5. Sketch the four loop phases for a text adventure game.

## ✅ Knowledge Check

1. What are the four basic responsibilities of a game loop?
2. Why is it useful to keep `input()` outside `apply_guess()`?
3. What problem can happen when a loop has no clear exit condition?
4. In the code example, which function updates the game state?
5. Why is returning display text easier to test than printing from every rule function?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: input, update, render, exit
END

CHECK 2
BEGIN
  CONSIDER: testability, reusable rules, terminal boundary
END

CHECK 3
BEGIN
  WATCH: infinite loop, stuck player, no finished state
END

CHECK 4
BEGIN
  LOOK AT: apply_guess, RoundState, attempts, won
END

CHECK 5
BEGIN
  CONSIDER: plain return value, assertion, no console capture
END
```

## 🔗 Resources

- [Official Python 3.14 tutorial: control flow tools](https://docs.python.org/3.14/tutorial/controlflow.html)
- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 tutorial: input and output](https://docs.python.org/3.14/tutorial/inputoutput.html)

## 🧭 Takeaways

- A game loop repeats input, update, render, and exit checks.
- Small rule functions make even simple games easier to test.
- Terminal games are a strong first step because they expose the architecture without graphics noise.
