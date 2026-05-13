from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum, auto
import unittest


class TransitionStatus(Enum):
    KEEP_PLAYING = auto()
    EXIT_LOCKED = auto()
    LEVEL_COMPLETE = auto()
    CAMPAIGN_COMPLETE = auto()


@dataclass(frozen=True)
class LevelGoal:
    level_id: str
    required_coins: int
    next_level_id: str | None


@dataclass(frozen=True)
class LevelRun:
    level_id: str
    coins_collected: int = 0
    reached_exit: bool = False


@dataclass(frozen=True)
class Campaign:
    current_level_id: str
    unlocked: frozenset[str]
    completed: frozenset[str] = frozenset()


GOALS = {
    "garden": LevelGoal("garden", required_coins=2, next_level_id="library"),
    "library": LevelGoal("library", required_coins=3, next_level_id="tower"),
    "tower": LevelGoal("tower", required_coins=1, next_level_id=None),
}


def evaluate_transition(goal: LevelGoal, run: LevelRun) -> TransitionStatus:
    if not run.reached_exit:
        return TransitionStatus.KEEP_PLAYING
    if run.coins_collected < goal.required_coins:
        return TransitionStatus.EXIT_LOCKED
    if goal.next_level_id is None:
        return TransitionStatus.CAMPAIGN_COMPLETE
    return TransitionStatus.LEVEL_COMPLETE


def apply_transition(campaign: Campaign, goal: LevelGoal, status: TransitionStatus) -> Campaign:
    if status is TransitionStatus.LEVEL_COMPLETE and goal.next_level_id is not None:
        return Campaign(
            current_level_id=goal.next_level_id,
            unlocked=campaign.unlocked | {goal.next_level_id},
            completed=campaign.completed | {goal.level_id},
        )
    if status is TransitionStatus.CAMPAIGN_COMPLETE:
        return replace(campaign, completed=campaign.completed | {goal.level_id})
    return campaign


def transition_message(status: TransitionStatus, missing_coins: int) -> str:
    if status is TransitionStatus.EXIT_LOCKED:
        return f"Exit locked: collect {missing_coins} more coin."
    if status is TransitionStatus.LEVEL_COMPLETE:
        return "Level complete. Next level unlocked."
    if status is TransitionStatus.CAMPAIGN_COMPLETE:
        return "Campaign complete. All levels cleared."
    return "Keep exploring."


class LevelTransitionTests(unittest.TestCase):
    def test_exit_stays_locked_until_goal_is_met(self) -> None:
        goal = GOALS["garden"]
        status = evaluate_transition(goal, LevelRun("garden", coins_collected=1, reached_exit=True))
        self.assertIs(status, TransitionStatus.EXIT_LOCKED)
        self.assertIn("collect 1", transition_message(status, goal.required_coins - 1))

    def test_completed_level_unlocks_next_level(self) -> None:
        campaign = Campaign("garden", frozenset({"garden"}))
        goal = GOALS["garden"]
        status = evaluate_transition(goal, LevelRun("garden", coins_collected=2, reached_exit=True))
        updated = apply_transition(campaign, goal, status)
        self.assertEqual(updated.current_level_id, "library")
        self.assertIn("library", updated.unlocked)
        self.assertIn("garden", updated.completed)

    def test_final_level_completes_campaign_without_next_level(self) -> None:
        campaign = Campaign("tower", frozenset({"garden", "library", "tower"}))
        goal = GOALS["tower"]
        status = evaluate_transition(goal, LevelRun("tower", coins_collected=1, reached_exit=True))
        updated = apply_transition(campaign, goal, status)
        self.assertIs(status, TransitionStatus.CAMPAIGN_COMPLETE)
        self.assertEqual(updated.current_level_id, "tower")
        self.assertIn("tower", updated.completed)


if __name__ == "__main__":
    unittest.main()
