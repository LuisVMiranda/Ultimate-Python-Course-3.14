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
