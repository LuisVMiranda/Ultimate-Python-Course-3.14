from __future__ import annotations

import argparse
import unittest
from dataclasses import dataclass, replace


WALL = "#"
FLOOR = "."
GOAL = "G"
PLAYER = "P"
CRATE = "C"
CRATE_ON_GOAL = "*"


@dataclass(frozen=True)
class Point:
    row: int
    column: int


@dataclass(frozen=True)
class Level:
    title: str
    tiles: tuple[str, ...]
    player_start: Point
    crate_start: Point
    goal: Point


@dataclass(frozen=True)
class GameState:
    player: Point
    crate: Point
    message: str = "Move with north, south, east, west, or quit."
    moves: int = 0
    finished: bool = False
    won: bool = False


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

DEFAULT_LEVEL = [
    "#######",
    "#P.CG.#",
    "#.....#",
    "#######",
]


def add_points(left: Point, right: Point) -> Point:
    return Point(left.row + right.row, left.column + right.column)


def normalize(text: str) -> str:
    return " ".join(text.strip().lower().split())


def parse_level(title: str, lines: list[str]) -> Level:
    if not lines:
        raise ValueError("Level must contain at least one row.")

    width = len(lines[0])
    player_starts: list[Point] = []
    crate_starts: list[Point] = []
    goals: list[Point] = []
    cleaned: list[str] = []

    for row_index, line in enumerate(lines):
        if len(line) != width:
            raise ValueError("Every level row must have the same width.")
        row_tiles: list[str] = []
        for column_index, tile in enumerate(line):
            point = Point(row_index, column_index)
            if tile == PLAYER:
                player_starts.append(point)
                row_tiles.append(FLOOR)
            elif tile == CRATE:
                crate_starts.append(point)
                row_tiles.append(FLOOR)
            elif tile == GOAL:
                goals.append(point)
                row_tiles.append(GOAL)
            elif tile in {WALL, FLOOR}:
                row_tiles.append(tile)
            else:
                raise ValueError(f"Unsupported tile: {tile!r}")
        cleaned.append("".join(row_tiles))

    if len(player_starts) != 1:
        raise ValueError("Level must contain exactly one player start.")
    if len(crate_starts) != 1:
        raise ValueError("Level must contain exactly one crate.")
    if len(goals) != 1:
        raise ValueError("Level must contain exactly one goal.")

    return Level(
        title=title,
        tiles=tuple(cleaned),
        player_start=player_starts[0],
        crate_start=crate_starts[0],
        goal=goals[0],
    )


def starting_state(level: Level) -> GameState:
    return GameState(player=level.player_start, crate=level.crate_start)


def tile_at(level: Level, point: Point) -> str | None:
    if point.row < 0 or point.row >= len(level.tiles):
        return None
    if point.column < 0 or point.column >= len(level.tiles[0]):
        return None
    return level.tiles[point.row][point.column]


def is_blocked_terrain(level: Level, point: Point) -> bool:
    tile = tile_at(level, point)
    return tile is None or tile == WALL


def parse_direction(command_text: str) -> str | None:
    command = normalize(command_text)
    return ALIASES.get(command, command) if command in DIRECTIONS or command in ALIASES else None


def apply_command(level: Level, state: GameState, command_text: str) -> GameState:
    if state.finished:
        return replace(state, message="The puzzle is already finished.")

    command = normalize(command_text)
    if command in {"quit", "exit"}:
        return replace(state, finished=True, won=False, message="You leave the puzzle.")

    direction = parse_direction(command)
    if direction is None:
        return replace(state, message="Unknown command. Use north, south, east, west, or quit.")

    delta = DIRECTIONS[direction]
    next_player = add_points(state.player, delta)

    if is_blocked_terrain(level, next_player):
        return replace(state, message="A wall blocks your path.")

    next_crate = state.crate
    if next_player == state.crate:
        pushed_crate = add_points(state.crate, delta)
        if is_blocked_terrain(level, pushed_crate) or pushed_crate == state.player:
            return replace(state, message="The crate cannot move that way.")
        next_crate = pushed_crate

    won = next_crate == level.goal
    message = "The crate slides onto the goal. You win." if won else f"You move {direction}."
    return GameState(
        player=next_player,
        crate=next_crate,
        message=message,
        moves=state.moves + 1,
        finished=won,
        won=won,
    )


def render(level: Level, state: GameState) -> str:
    rows: list[str] = []
    for row_index, row in enumerate(level.tiles):
        cells: list[str] = []
        for column_index, tile in enumerate(row):
            point = Point(row_index, column_index)
            if point == state.player:
                cells.append(PLAYER)
            elif point == state.crate:
                cells.append(CRATE_ON_GOAL if point == level.goal else CRATE)
            else:
                cells.append(tile)
        rows.append("".join(cells))

    status = "won" if state.won else "finished" if state.finished else "playing"
    return (
        f"== {level.title} ==\n"
        f"{'\n'.join(rows)}\n"
        f"Moves: {state.moves}\n"
        f"Status: {status}\n"
        f"{state.message}"
    )


def run_terminal_game() -> None:
    level = parse_level("Crate Training Room", DEFAULT_LEVEL)
    state = starting_state(level)
    print(render(level, state))
    while not state.finished:
        state = apply_command(level, state, input("> "))
        print(render(level, state))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Play or test a small terminal grid puzzle.")
    parser.add_argument("--play", action="store_true", help="Start the interactive terminal puzzle.")
    parser.add_argument("--test", action="store_true", help="Run the built-in tests. This is the default.")
    return parser


class GridPuzzleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.level = parse_level("Test Room", DEFAULT_LEVEL)

    def play(self, commands: list[str]) -> GameState:
        state = starting_state(self.level)
        for command in commands:
            state = apply_command(self.level, state, command)
        return state

    def test_wall_blocks_player(self) -> None:
        state = self.play(["north"])
        self.assertEqual(state.player, self.level.player_start)
        self.assertEqual(state.moves, 0)
        self.assertIn("wall", state.message)

    def test_valid_move_updates_position(self) -> None:
        state = self.play(["south"])
        self.assertEqual(state.player, Point(2, 1))
        self.assertEqual(state.moves, 1)

    def test_crate_can_be_pushed_onto_goal(self) -> None:
        state = self.play(["east", "east", "east"])
        self.assertTrue(state.won)
        self.assertTrue(state.finished)
        self.assertEqual(state.crate, self.level.goal)

    def test_invalid_command_does_not_move(self) -> None:
        state = self.play(["dance"])
        self.assertEqual(state.player, self.level.player_start)
        self.assertEqual(state.crate, self.level.crate_start)
        self.assertEqual(state.moves, 0)

    def test_finished_puzzle_rejects_extra_moves(self) -> None:
        state = self.play(["east", "east", "east", "west"])
        self.assertEqual(state.crate, self.level.goal)
        self.assertTrue(state.won)
        self.assertIn("already finished", state.message)


if __name__ == "__main__":
    args = build_parser().parse_args()
    if args.play:
        run_terminal_game()
    else:
        unittest.main(argv=["grid-puzzle-tests"], exit=False)