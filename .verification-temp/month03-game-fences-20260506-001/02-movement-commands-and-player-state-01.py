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