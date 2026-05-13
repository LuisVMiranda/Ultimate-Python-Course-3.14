# Spawning, Difficulty, And Pacing

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why enemy spawning is a pacing tool.
- Use a seeded random generator for deterministic tests.
- Scale spawn timing without overwhelming the player.
- Avoid repeated per-frame asset or level parsing.

## 🧠 Layman Explanation

Spawning is deciding when and where new enemies enter the game. Good spawning feels challenging but fair. Bad spawning feels like the game is throwing surprises without rules.

> Key mental model: difficulty is not just more enemies; it is pressure the player can read and respond to.

## 🌍 Why This Matters

Pacing is part of professional game feel. A small arcade game needs spawn rules that respect the player, the map, and performance. If the game creates enemies randomly on top of the player or reloads data every frame, the code becomes unfair and inefficient.

## 📚 Concept Walkthrough

| Pacing Tool | What It Controls | Safety Check |
|---|---|---|
| Spawn interval | Time between enemies | Minimum interval |
| Spawn lane | Entry position | Not on player |
| Difficulty level | Pressure over time | Gradual changes |
| Enemy cap | Maximum active enemies | Avoid overload |

## 💻 Code Example

```python
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class SpawnRule:
    base_interval_ticks: int
    minimum_interval_ticks: int
    max_active_enemies: int


@dataclass(frozen=True)
class SpawnPlan:
    should_spawn: bool
    lane: int | None
    next_interval_ticks: int


def scaled_interval(rule: SpawnRule, difficulty_level: int) -> int:
    reduction = max(0, difficulty_level - 1) * 8
    return max(rule.minimum_interval_ticks, rule.base_interval_ticks - reduction)


def choose_spawn_lane(rng: random.Random, lanes: tuple[int, ...], blocked_lane: int) -> int:
    allowed = [lane for lane in lanes if lane != blocked_lane]
    if not allowed:
        raise ValueError("at least one lane must be available")
    return rng.choice(allowed)


def plan_spawn(
    *,
    ticks_since_last_spawn: int,
    active_enemies: int,
    difficulty_level: int,
    player_lane: int,
    lanes: tuple[int, ...],
    rule: SpawnRule,
    rng: random.Random,
) -> SpawnPlan:
    interval = scaled_interval(rule, difficulty_level)
    if active_enemies >= rule.max_active_enemies:
        return SpawnPlan(False, None, interval)
    if ticks_since_last_spawn < interval:
        return SpawnPlan(False, None, interval)
    return SpawnPlan(True, choose_spawn_lane(rng, lanes, player_lane), interval)


rule = SpawnRule(base_interval_ticks=120, minimum_interval_ticks=45, max_active_enemies=4)
rng = random.Random(42)
plan = plan_spawn(
    ticks_since_last_spawn=120,
    active_enemies=2,
    difficulty_level=3,
    player_lane=1,
    lanes=(0, 1, 2),
    rule=rule,
    rng=rng,
)
print(plan)
```

The random generator is passed in. That lets tests use a known seed instead of hoping the next random value behaves.

## ⚠️ Common Mistakes

- Spawning enemies directly on the player.
- Increasing difficulty by removing all recovery time.
- Ignoring maximum active enemy counts.
- Loading images, sounds, or level files inside the spawn decision.
- Using unseeded randomness in tests.

## 💡 Reminder

Fair difficulty gives the player readable pressure, not invisible punishment.

## 🧼 Clean-Code Lens

- Keep spawn rules in data.
- Pass random generators into functions that need randomness.
- Keep a maximum active enemy count.
- Load assets and level data once, then reuse them during the frame loop.

## 🧪 Practice Tasks

1. Add a safe-zone distance instead of blocking only the player's lane.
2. Add a `boss_warning_ticks` value before a boss spawn.
3. Write a test where active enemies already reach the cap.
4. Add a difficulty level limit from 1 to 10.
5. Explain why spawn rules should not read local save files every frame.

## ✅ Knowledge Check

1. Why is spawning part of game pacing?
2. What does the enemy cap protect?
3. Why does the example pass in `random.Random`?
4. Why should spawn intervals have a minimum?
5. What kind of work should stay out of the spawn decision?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: distance from player, allowed lanes, fallback
END

TASK 2
BEGIN
  CONSIDER: warning state, HUD message, delayed spawn
END

TASK 3
BEGIN
  CONSIDER: active_enemies, max_active_enemies, should_spawn false
END

TASK 4
BEGIN
  CONSIDER: validation, minimum, maximum, clear error
END

TASK 5
BEGIN
  CONSIDER: disk cost, privacy boundary, event-based loading
END
```

## 🔗 Resources

- [Official Python documentation: random](https://docs.python.org/3.14/library/random.html)
- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [pygame-ce documentation: time](https://pyga.me/docs/ref/time.html)
- [pygame-ce documentation: event](https://pyga.me/docs/ref/event.html)

## 🧭 Takeaways

- Spawn rules shape the player's sense of fairness.
- Seeded randomness makes behavior testable.
- Enemy caps protect performance and readability.
- Per-frame decisions should avoid disk, network, and repeated asset work.

