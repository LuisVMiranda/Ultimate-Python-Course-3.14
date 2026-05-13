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
