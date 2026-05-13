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
