from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
import unittest


Position = tuple[int, int]


class Outcome(Enum):
    MOVED = auto()
    BLOCKED = auto()
    EXIT_LOCKED = auto()
    LEVEL_COMPLETE = auto()


@dataclass(frozen=True)
class TinyLevel:
    level_id: str
    start: Position
    exit: Position
    walls: frozenset[Position]
    coins: frozenset[Position]


@dataclass(frozen=True)
class TinyState:
    position: Position
    coins_left: frozenset[Position]


LEVELS = (
    TinyLevel("one", (1, 1), (1, 3), frozenset({(0, 1), (2, 1)}), frozenset({(1, 2)})),
    TinyLevel("two", (2, 1), (2, 3), frozenset({(1, 1), (3, 1)}), frozenset({(2, 2)})),
)


def move(position: Position, command: str) -> Position:
    row, column = position
    deltas = {
        "up": (-1, 0),
        "down": (1, 0),
        "left": (0, -1),
        "right": (0, 1),
    }
    row_delta, column_delta = deltas.get(command, (0, 0))
    return (row + row_delta, column + column_delta)


def apply_command(level: TinyLevel, state: TinyState, command: str) -> tuple[TinyState, Outcome]:
    candidate = move(state.position, command)
    if candidate in level.walls:
        return state, Outcome.BLOCKED

    coins_left = state.coins_left - {candidate}
    updated = TinyState(candidate, coins_left)

    if candidate == level.exit:
        if coins_left:
            return updated, Outcome.EXIT_LOCKED
        return updated, Outcome.LEVEL_COMPLETE
    return updated, Outcome.MOVED


class MultiLevelRuleTests(unittest.TestCase):
    def test_wall_blocks_on_multiple_levels(self) -> None:
        for level in LEVELS:
            with self.subTest(level=level.level_id):
                state = TinyState(level.start, level.coins)
                updated, outcome = apply_command(level, state, "up")
                self.assertEqual(updated.position, level.start)
                self.assertIs(outcome, Outcome.BLOCKED)

    def test_coin_is_removed_when_player_moves_onto_it(self) -> None:
        level = LEVELS[0]
        state = TinyState(level.start, level.coins)
        updated, outcome = apply_command(level, state, "right")
        self.assertIs(outcome, Outcome.MOVED)
        self.assertEqual(updated.coins_left, frozenset())

    def test_exit_is_locked_when_coins_remain(self) -> None:
        level = LEVELS[0]
        state = TinyState((1, 2), level.coins)
        updated, outcome = apply_command(level, state, "right")
        self.assertEqual(updated.position, level.exit)
        self.assertIs(outcome, Outcome.EXIT_LOCKED)

    def test_exit_completes_level_after_coin_is_collected(self) -> None:
        level = LEVELS[0]
        state = TinyState((1, 2), frozenset())
        updated, outcome = apply_command(level, state, "right")
        self.assertEqual(updated.position, level.exit)
        self.assertIs(outcome, Outcome.LEVEL_COMPLETE)


if __name__ == "__main__":
    unittest.main()
