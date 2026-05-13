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
