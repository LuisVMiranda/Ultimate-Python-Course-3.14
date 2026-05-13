# Level Transitions, Goals, and Unlocks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Model level status with clear names.
- Decide when a level is complete.
- Unlock the next level without special-case branching everywhere.
- Keep transition feedback separate from rendering.

## 🧠 Layman Explanation

A level transition is the moment the game says, "You did enough here; move to the next stage." That moment should be clear. The player should know whether the exit is locked, whether the objective is complete, and what changed after winning.

If a transition is vague, players get confused and code gets fragile. A door might open too early. A level might unlock twice. A final level might try to load a level that does not exist.

> Key mental model: a transition is a rule decision first and a visual effect second.

## 🌍 Why This Matters

Professional games spend a lot of effort on transitions because they protect player flow. Even a tiny arcade game needs honest rules: collect all required items, reach the exit, show a message, then unlock or finish.

| Situation | Rule Question | Feedback |
|---|---|---|
| Player reaches exit early | Is the objective complete? | "Exit locked: collect 2 more." |
| Player completes objective | What becomes available? | "Exit unlocked." |
| Player finishes normal level | What level is next? | "Level complete." |
| Player finishes final level | Is campaign done? | "Campaign clear." |

## 📚 Concept Walkthrough

The clean approach is to use a small status enum. The enum makes the outcome explicit:

- `KEEP_PLAYING`: nothing major changed.
- `EXIT_LOCKED`: the player reached the exit too early.
- `LEVEL_COMPLETE`: the level is finished and the campaign can advance.
- `CAMPAIGN_COMPLETE`: the final level is finished.

The renderer can turn these statuses into text, sound, animation, or a screen later.

## 💻 Code Example

```python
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
```

The transition result is data. That means the same rule can drive a HUD message, a sound event, an animation, or a menu screen without rewriting the rule.

## ⚠️ Common Mistakes

- Unlocking a level inside the drawing function.
- Using `True` or `False` for too many different outcomes.
- Forgetting the final level has no next level.
- Showing "level complete" before updating campaign progress.
- Making exit collision automatically win even when objectives are missing.

## 💡 Reminder

Name the transition outcome. Do not hide major game events inside anonymous booleans.

## 🧼 Clean-Code Lens

- Use `Enum` values for distinct transition outcomes.
- Let the progression function update campaign state.
- Let rendering decide how to display the result.
- Keep final-level logic explicit.
- Test locked exits and final victory, not only the happy path.

## 🧪 Practice Tasks

1. Add a `"boss"` level that unlocks after `"tower"`.
2. Add a `best_moves` field and update it only when a level is completed.
3. Add a `PERFECT_CLEAR` status for collecting all coins under a move limit.
4. Write a test where the player reaches the exit with zero coins.
5. Explain how a sound system could use `TransitionStatus` without changing the rule code.

## ✅ Knowledge Check

1. Why is an enum clearer than several booleans for transition state?
2. What prevents the final level from loading a missing next level?
3. Which function unlocks the next level?
4. Why should drawing code not update campaign progress?
5. What should the game tell the player when the exit is locked?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  COMPARE: named outcomes, fewer ambiguous flags
END

CHECK 2
BEGIN
  LOOK AT: next_level_id is None, CAMPAIGN_COMPLETE
END

CHECK 3
BEGIN
  USE: apply_transition, unlocked set, completed set
END

CHECK 4
BEGIN
  SEPARATE: rules, rendering, side effects
END

CHECK 5
BEGIN
  INCLUDE: missing objective count, clear feedback
END
```

## 🔗 Resources

- [Official Python 3.14 enum documentation](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [pygame-ce event documentation](https://pyga.me/docs/ref/event.html)

## 🧭 Takeaways

- Level transitions are game rules before they are visuals.
- Explicit statuses make locked exits, normal completion, and final victory easier to test.
- Campaign progress should update in one predictable place.
