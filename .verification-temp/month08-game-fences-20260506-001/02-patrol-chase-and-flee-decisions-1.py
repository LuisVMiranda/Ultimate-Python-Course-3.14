from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class Point:
    row: int
    col: int


@dataclass(frozen=True)
class Enemy:
    position: Point
    patrol_route: tuple[Point, ...]
    patrol_index: int = 0


DIRECTIONS = (
    Point(-1, 0),
    Point(0, 1),
    Point(1, 0),
    Point(0, -1),
)


def add_points(left: Point, right: Point) -> Point:
    return Point(left.row + right.row, left.col + right.col)


def manhattan_distance(left: Point, right: Point) -> int:
    return abs(left.row - right.row) + abs(left.col - right.col)


def valid_neighbors(position: Point, walkable: set[Point]) -> list[Point]:
    return [
        candidate
        for delta in DIRECTIONS
        if (candidate := add_points(position, delta)) in walkable
    ]


def choose_chase_step(enemy_position: Point, player_position: Point, walkable: set[Point]) -> Point:
    options = valid_neighbors(enemy_position, walkable)
    if not options:
        return enemy_position
    return min(options, key=lambda point: (manhattan_distance(point, player_position), point))


def choose_flee_step(enemy_position: Point, player_position: Point, walkable: set[Point]) -> Point:
    options = valid_neighbors(enemy_position, walkable)
    if not options:
        return enemy_position
    return max(options, key=lambda point: (manhattan_distance(point, player_position), point))


def choose_patrol_step(enemy: Enemy) -> Enemy:
    if not enemy.patrol_route:
        return enemy
    next_index = (enemy.patrol_index + 1) % len(enemy.patrol_route)
    return Enemy(position=enemy.patrol_route[next_index], patrol_route=enemy.patrol_route, patrol_index=next_index)


walkable_tiles = {Point(row, col) for row in range(3) for col in range(5)}
player = Point(1, 4)
enemy = Enemy(position=Point(1, 1), patrol_route=(Point(1, 1), Point(1, 2), Point(1, 3)))

print("chase:", choose_chase_step(enemy.position, player, walkable_tiles))
print("flee:", choose_flee_step(enemy.position, player, walkable_tiles))
print("patrol:", choose_patrol_step(enemy).position)