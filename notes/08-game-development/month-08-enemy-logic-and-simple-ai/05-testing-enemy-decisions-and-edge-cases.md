# Testing Enemy Decisions And Edge Cases

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write tests for enemy state and movement decisions.
- Cover blocked movement, collision, and spawn edge cases.
- Separate deterministic rule tests from interactive playtesting.
- Explain why testing simple AI protects game feel.

## 🧠 Layman Explanation

Testing AI does not mean proving the enemy is fun. It means proving the enemy follows the rules you wrote. Playtesting checks fun. Unit tests check promises.

> Key mental model: tests protect the rules; playtesting judges the feel.

## 🌍 Why This Matters

Games often break when small rule changes have hidden side effects. A chase enemy might walk through walls after a refactor. A spawn rule might ignore the enemy cap. Tests catch those issues before a human playtester has to notice them by accident.

## 📚 Concept Walkthrough

| Test Type | Checks | Example Failure |
|---|---|---|
| State test | Which behavior is selected | Low-health enemy still chases |
| Movement test | Which tile is chosen | Enemy walks into wall |
| Collision test | Contact result | Player takes repeated damage |
| Spawn test | Pacing decision | Spawn ignores active cap |

## 💻 Code Example

```python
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
```

These tests do not open a window. They test the promises that make the later window behavior trustworthy.

## ⚠️ Common Mistakes

- Testing only the happy path where the enemy can move normally.
- Forgetting blocked movement and equal-distance ties.
- Using live keyboard input in unit tests.
- Testing visuals before testing rules.
- Treating one green test as proof the enemy is fun.

## 💡 Reminder

Unit tests make enemy behavior reliable; playtesting makes it enjoyable.

## 🧼 Clean-Code Lens

- Test one rule per test where possible.
- Name tests after the behavior they protect.
- Keep test fixtures small.
- Avoid real-time waits, windows, audio, and unseeded randomness in rule tests.

## 🧪 Practice Tasks

1. Add a test for equal-distance tie-breaking.
2. Add a test where a fleeing enemy chooses the farther tile.
3. Add a spawn-cap test using the previous lesson's rule.
4. Add a collision cooldown test.
5. Write a playtest checklist for enemy fairness.

## ✅ Knowledge Check

1. What is the difference between rule testing and playtesting?
2. Why should unit tests avoid keyboard input?
3. What bug does `test_blocked_enemy_waits` prevent?
4. Why should tests include low-health enemy behavior?
5. What should playtesting check that unit tests cannot?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: two valid options, same distance, stable order
END

TASK 2
BEGIN
  CONSIDER: max distance, walkable options, player position
END

TASK 3
BEGIN
  CONSIDER: active count, cap, should_spawn false
END

TASK 4
BEGIN
  CONSIDER: invulnerable ticks, repeated overlap, no extra damage
END

TASK 5
BEGIN
  CONSIDER: readability, fairness, difficulty, feedback
END
```

## 🔗 Resources

- [Official Python documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [pygame-ce documentation: sprite collisions](https://pyga.me/docs/ref/sprite.html)

## 🧭 Takeaways

- Tests can protect enemy rules before graphics are involved.
- Edge cases matter because players find them quickly.
- Deterministic tests keep debugging focused.
- Playtesting remains necessary after rule tests pass.

