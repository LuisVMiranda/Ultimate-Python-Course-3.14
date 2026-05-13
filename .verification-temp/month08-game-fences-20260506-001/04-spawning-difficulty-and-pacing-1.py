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