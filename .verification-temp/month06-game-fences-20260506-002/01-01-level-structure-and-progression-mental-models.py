from __future__ import annotations

from dataclasses import dataclass, replace
import unittest


@dataclass(frozen=True)
class LevelDefinition:
    level_id: str
    title: str
    recommended_order: int
    coin_goal: int


@dataclass(frozen=True)
class LevelAttempt:
    level_id: str
    coins_collected: int = 0
    moves_used: int = 0


@dataclass(frozen=True)
class CampaignProgress:
    unlocked: frozenset[str]
    completed: frozenset[str] = frozenset()


LEVELS = (
    LevelDefinition("garden", "Garden Warmup", 1, 2),
    LevelDefinition("library", "Library Switchbacks", 2, 3),
    LevelDefinition("tower", "Tower Sprint", 3, 4),
)


def level_lookup(levels: tuple[LevelDefinition, ...]) -> dict[str, LevelDefinition]:
    return {level.level_id: level for level in levels}


def can_enter(level_id: str, progress: CampaignProgress) -> bool:
    return level_id in progress.unlocked


def record_coin(attempt: LevelAttempt) -> LevelAttempt:
    return replace(attempt, coins_collected=attempt.coins_collected + 1)


def is_goal_met(level: LevelDefinition, attempt: LevelAttempt) -> bool:
    return attempt.level_id == level.level_id and attempt.coins_collected >= level.coin_goal


def complete_level(levels: tuple[LevelDefinition, ...], progress: CampaignProgress, attempt: LevelAttempt) -> CampaignProgress:
    lookup = level_lookup(levels)
    level = lookup[attempt.level_id]
    if not is_goal_met(level, attempt):
        return progress

    completed = progress.completed | {level.level_id}
    unlocked = set(progress.unlocked)
    next_order = level.recommended_order + 1
    for candidate in levels:
        if candidate.recommended_order == next_order:
            unlocked.add(candidate.level_id)
    return CampaignProgress(frozenset(unlocked), frozenset(completed))


class LevelStructureTests(unittest.TestCase):
    def test_player_can_enter_only_unlocked_levels(self) -> None:
        progress = CampaignProgress(frozenset({"garden"}))
        self.assertTrue(can_enter("garden", progress))
        self.assertFalse(can_enter("tower", progress))

    def test_attempt_does_not_mutate_level_definition(self) -> None:
        level = LEVELS[0]
        attempt = record_coin(LevelAttempt(level.level_id))
        self.assertEqual(level.coin_goal, 2)
        self.assertEqual(attempt.coins_collected, 1)

    def test_completion_unlocks_next_level(self) -> None:
        progress = CampaignProgress(frozenset({"garden"}))
        attempt = LevelAttempt("garden", coins_collected=2)
        updated = complete_level(LEVELS, progress, attempt)
        self.assertIn("garden", updated.completed)
        self.assertIn("library", updated.unlocked)


if __name__ == "__main__":
    unittest.main()
