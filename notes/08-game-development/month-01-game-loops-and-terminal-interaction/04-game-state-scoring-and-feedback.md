# Game State, Scoring, and Feedback

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Model game state with a small dataclass.
- Track attempts, remaining turns, score, and finished status.
- Keep scoring rules separate from terminal rendering.
- Write feedback that helps the player understand what happened.

## 🧠 Layman Explanation

Game state is the scorecard and memory of the game. It remembers the secret number, how many guesses the player made, whether the game is finished, and what feedback should be shown next.

Without state, the game forgets what happened. With messy state, the game becomes hard to reason about. With clear state, every turn is easier to explain and test.

> Key mental model: state is the game's memory, and each turn should update that memory in a predictable way.

## 🌍 Why This Matters

Games are full of changing facts: health, score, inventory, timers, positions, levels, and win conditions. A number game is a small, safe place to practice the same idea.

| State Field | Why It Exists |
|---|---|
| `secret` | The target value the player is trying to find |
| `attempts_used` | Tracks how much of the challenge is spent |
| `max_attempts` | Creates a lose condition |
| `finished` | Tells the loop when to stop |
| `score` | Rewards efficient play |
| `feedback` | Gives the renderer a message to show |

Scoring should be understandable. If a player wins in fewer attempts, the score can be higher. If the player loses, the score can be zero.

## 📚 Concept Walkthrough

One clean pattern is to use immutable state. Each turn returns a new state. That sounds formal, but it is simple: instead of changing the old scorecard in place, the function writes a new scorecard for the next loop beat.

| Rule | Example |
|---|---|
| A finished game ignores new guesses | A late guess cannot change a win |
| Invalid input is handled before scoring | Bad text does not reach this function |
| A correct guess finishes the game | `finished=True`, `won=True` |
| Attempts cannot exceed the limit | Losing happens when the limit is reached |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class NumberGameState:
    secret: int
    max_attempts: int
    attempts_used: int = 0
    finished: bool = False
    won: bool = False
    feedback: str = "Guess the secret number."
    score: int = 0


def calculate_score(max_attempts: int, attempts_used: int, won: bool) -> int:
    if not won:
        return 0
    remaining = max_attempts - attempts_used
    return 100 + (remaining * 25)


def apply_valid_guess(state: NumberGameState, guess: int) -> NumberGameState:
    if state.finished:
        return state

    attempts_used = state.attempts_used + 1
    if guess == state.secret:
        score = calculate_score(state.max_attempts, attempts_used, won=True)
        return NumberGameState(
            secret=state.secret,
            max_attempts=state.max_attempts,
            attempts_used=attempts_used,
            finished=True,
            won=True,
            feedback="Correct. You found the number.",
            score=score,
        )

    if attempts_used >= state.max_attempts:
        return NumberGameState(
            secret=state.secret,
            max_attempts=state.max_attempts,
            attempts_used=attempts_used,
            finished=True,
            won=False,
            feedback=f"No attempts left. The number was {state.secret}.",
            score=0,
        )

    direction = "Too low." if guess < state.secret else "Too high."
    remaining = state.max_attempts - attempts_used
    return NumberGameState(
        secret=state.secret,
        max_attempts=state.max_attempts,
        attempts_used=attempts_used,
        finished=False,
        won=False,
        feedback=f"{direction} Attempts remaining: {remaining}.",
        score=0,
    )


def render_state(state: NumberGameState) -> str:
    return f"{state.feedback} Score: {state.score}"


if __name__ == "__main__":
    state = NumberGameState(secret=6, max_attempts=3)
    for guess in [2, 8, 6]:
        state = apply_valid_guess(state, guess)
        print(render_state(state))
        if state.finished:
            break
```

The update function assumes the guess is already valid. That keeps this lesson focused on state and scoring, while the previous lesson owns parsing.

## ⚠️ Common Mistakes

- Letting score change after the game is already finished.
- Charging attempts for invalid text before the parser has accepted it.
- Making the score formula mysterious or undocumented.
- Mixing rendering decisions into the scoring function.
- Forgetting to test the losing path.

## 💡 Reminder

The player should understand why the score changed. Clear feedback is part of fair game design.

## 🧼 Clean-Code Lens

- Keep one function for scoring and one function for state updates.
- Use field names that read like rules.
- Return unchanged state when the game is already finished.
- Keep feedback specific enough for the next player decision.
- Test both win and lose outcomes.

## 🧪 Practice Tasks

1. Change the score formula so a first-guess win earns a bonus.
2. Add a `difficulty_name` field to the state.
3. Write a table of expected scores for wins on attempts 1, 2, and 3.
4. Explain why losing should set `finished=True`.
5. Add a scripted sequence that reaches the lose condition.

## ✅ Knowledge Check

1. What does game state remember?
2. Why should invalid text be handled before `apply_valid_guess()`?
3. What prevents guesses after the game is finished from changing the score?
4. Which function owns the score formula?
5. Why should the losing path be tested?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: secret, attempts, finished, won, feedback, score
END

CHECK 2
BEGIN
  CONSIDER: parser boundary, accepted guess, fair attempt count
END

CHECK 3
BEGIN
  LOOK AT: if state.finished, return state
END

CHECK 4
BEGIN
  LOOK AT: calculate_score
END

CHECK 5
BEGIN
  WATCH: max attempts, finish flag, score zero
END
```

## 🔗 Resources

- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 tutorial: more control flow tools](https://docs.python.org/3.14/tutorial/controlflow.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Game state is the structured memory of the current session.
- Scoring should be separate, understandable, and testable.
- Feedback should help the player make the next decision.
