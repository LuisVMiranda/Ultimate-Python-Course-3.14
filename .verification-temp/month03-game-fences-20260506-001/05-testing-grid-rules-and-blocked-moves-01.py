from __future__ import annotations

import unittest
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Point:
    row: int
    column: int


@dataclass(frozen=True)
class Level:
    tiles: tuple[str, ...]
    goal: Point


@dataclass(frozen=True)
class GameState:
    player: Point
    message: str = "Ready."
    won: bool = False


DIRECTIONS: dict[str, Point] = {
    "north": Point(-1, 0),
    "south": Point(1, 0),
    "west": Point(0, -1),
    "east": Point(0, 1),
}


def tile_at(level: Level, point: Point) -> str | None:
    if point.row < 0 or point.row >= len(level.tiles):
        return None
    if point.column < 0 or point.column >= len(level.tiles[0]):
        return None
    return level.tiles[point.row][point.column]


def add_points(left: Point, right: Point) -> Point:
    return Point(left.row + right.row, left.column + right.column)


def step(level: Level, state: GameState, direction: str) -> GameState:
    if direction not in DIRECTIONS:
        return replace(state, message="Unknown direction.")

    target = add_points(state.player, DIRECTIONS[direction])
    tile = tile_at(level, target)
    if tile is None or tile == "#":
        return replace(state, message="Blocked.")
    return GameState(player=target, message="Moved.", won=target == level.goal)


class GridRuleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.level = Level(
            tiles=(
                "#####",
                "#...#",
                "#.G.#",
                "#####",
            ),
            goal=Point(2, 2),
        )

    def test_valid_move_changes_position(self) -> None:
        state = step(self.level, GameState(Point(1, 1)), "east")
        self.assertEqual(state.player, Point(1, 2))
        self.assertFalse(state.won)

    def test_wall_blocks_movement(self) -> None:
        start = GameState(Point(1, 1))
        state = step(self.level, start, "north")
        self.assertEqual(state.player, start.player)
        self.assertIn("Blocked", state.message)

    def test_goal_marks_win(self) -> None:
        state = step(self.level, GameState(Point(2, 1)), "east")
        self.assertEqual(state.player, Point(2, 2))
        self.assertTrue(state.won)

    def test_unknown_direction_does_not_move(self) -> None:
        start = GameState(Point(1, 1))
        state = step(self.level, start, "jump")
        self.assertEqual(state.player, start.player)
        self.assertFalse(state.won)


if __name__ == "__main__":
    unittest.main()