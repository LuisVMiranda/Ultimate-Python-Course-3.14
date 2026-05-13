# Patrol, Chase, And Flee Decisions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Represent a grid enemy and player with small data classes.
- Write patrol, chase, and flee movement decisions.
- Keep movement deterministic so tests can predict it.
- Explain why simple AI should avoid expensive pathfinding until needed.

## 🧠 Layman Explanation

Movement AI is a set of small choices. A patrolling enemy follows a route. A chasing enemy chooses a step that gets closer. A fleeing enemy chooses a step that gets farther away.

> Key mental model: an enemy does not need a perfect plan every frame; it needs a clear next step.

## 🌍 Why This Matters

Many playable games start with simple steering rules. Even large studios use cheap rules for minor enemies because perfect intelligence can feel unfair and cost too much CPU time. A beginner should learn to make a predictable enemy first, then improve it with measurement and playtesting.

## 📚 Concept Walkthrough

| Behavior | Decision Question | Performance Habit |
|---|---|---|
| Patrol | What is the next route tile? | Store the route once |
| Chase | Which valid step reduces distance? | Check nearby options only |
| Flee | Which valid step increases distance? | Avoid full-map searches |
| Wait | Is every move blocked? | Return current position |

## 💻 Code Example

```python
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
```

The `key` functions include a tie-breaker using the `Point` itself. That makes the result stable when two moves are equally good.

## ⚠️ Common Mistakes

- Recomputing a full route when one nearby step is enough.
- Letting enemies move through walls because neighbors were not validated.
- Choosing randomly in tests without a seeded random generator.
- Making tie cases unpredictable.
- Treating clever enemy movement as more important than fair player feedback.

## 💡 Reminder

Make one enemy step correct before you try to make the enemy clever.

## 🧼 Clean-Code Lens

- Keep coordinates immutable when they represent a moment in time.
- Keep distance math in a named helper.
- Validate movement through `walkable` tiles.
- Make ties deterministic so tests and debugging stay calm.

## 🧪 Practice Tasks

1. Add diagonal movement as an optional mode.
2. Block the enemy from stepping onto a hazard tile.
3. Add a `choose_wait_or_chase` function for slow enemies that move every other turn.
4. Create a patrol route with four corners of a room.
5. Explain when this approach is better than full pathfinding.

## ✅ Knowledge Check

1. What does Manhattan distance measure on a grid?
2. Why does `choose_chase_step` validate neighbors before choosing?
3. Why is a deterministic tie-breaker useful?
4. What happens when every neighbor is blocked?
5. Why should a beginner avoid expensive pathfinding at this point?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: extra deltas, corner clipping, test cases
END

TASK 2
BEGIN
  CONSIDER: walkable minus hazards, boundary validation
END

TASK 3
BEGIN
  CONSIDER: turn counter, modulo, keep current position
END

TASK 4
BEGIN
  CONSIDER: ordered points, wraparound, patrol_index
END

TASK 5
BEGIN
  CONSIDER: small maps, cheap checks, readable behavior
END
```

## 🔗 Resources

- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python documentation: Built-in Types](https://docs.python.org/3.14/library/stdtypes.html)
- [Official Python tutorial: Data Structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [pygame-ce documentation: Rect](https://pyga.me/docs/ref/rect.html)

## 🧭 Takeaways

- Patrol, chase, and flee can all be small next-step decisions.
- Movement options must be validated before selection.
- Stable tie-breaking improves tests and debugging.
- Simple AI should be measured before it becomes complex.
