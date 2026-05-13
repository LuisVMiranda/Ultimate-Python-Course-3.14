import unittest
from dataclasses import dataclass
from enum import Enum, auto


class EnemyState(Enum):
    PATROL = auto()
    CHASE = auto()
    FLEE = auto()


@dataclass(frozen=True, order=True)
class Point:
    row: int
    col: int


def distance(left: Point, right: Point) -> int:
    return abs(left.row - right.row) + abs(left.col - right.col)


def choose_state(enemy_health: int, enemy_position: Point, player_position: Point) -> EnemyState:
    if enemy_health <= 2:
        return EnemyState.FLEE
    if distance(enemy_position, player_position) <= 4:
        return EnemyState.CHASE
    return EnemyState.PATROL


def choose_step(enemy_position: Point, player_position: Point, walkable: set[Point]) -> Point:
    options = [
        Point(enemy_position.row - 1, enemy_position.col),
        Point(enemy_position.row, enemy_position.col + 1),
        Point(enemy_position.row + 1, enemy_position.col),
        Point(enemy_position.row, enemy_position.col - 1),
    ]
    valid_options = [point for point in options if point in walkable]
    if not valid_options:
        return enemy_position
    return min(valid_options, key=lambda point: (distance(point, player_position), point))


class EnemyDecisionTests(unittest.TestCase):
    def test_low_health_enemy_flees_even_when_close(self) -> None:
        state = choose_state(1, Point(2, 2), Point(2, 3))
        self.assertEqual(state, EnemyState.FLEE)

    def test_far_enemy_patrols(self) -> None:
        state = choose_state(5, Point(0, 0), Point(5, 5))
        self.assertEqual(state, EnemyState.PATROL)

    def test_chase_step_uses_only_walkable_tiles(self) -> None:
        walkable = {Point(1, 1), Point(1, 2)}
        self.assertEqual(choose_step(Point(1, 1), Point(1, 3), walkable), Point(1, 2))

    def test_blocked_enemy_waits(self) -> None:
        self.assertEqual(choose_step(Point(2, 2), Point(2, 3), set()), Point(2, 2))


if __name__ == "__main__":
    unittest.main(argv=["enemy-decision-tests"], exit=False)