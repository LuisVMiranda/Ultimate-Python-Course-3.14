# Level Structure and Progression Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a game level in plain language.
- Separate level data from player progress.
- Model a small ordered campaign with clean Python objects.
- Identify common level-progression mistakes before they become bugs.

## 🧠 Layman Explanation

A level is like a room in a building. The room has a layout, doors, walls, rewards, and rules. The player has a different kind of information: where they are, what they collected, and which rooms they have already finished.

If you mix those two ideas, the game becomes hard to reason about. A wall should not disappear just because the player lost a life unless the rules say so. A completed level should stay completed even if the player later opens another screen. Good game code keeps "what the level is" separate from "what the player has done."

> Key mental model: level data is the map; progression is the travel journal.

## 🌍 Why This Matters

Small games often break when the developer adds the second or third level. The first level works because everything is hard-coded. Then the next level needs different coins, a different start position, a different exit, and a different unlock rule. Without structure, the code turns into special cases.

| Concept | Plain Meaning | Professional Use |
|---|---|---|
| Level definition | The fixed design of one stage | Store layout, title, and objective |
| Run state | What is happening during one attempt | Track score, position, collected objects |
| Campaign progress | What the player has unlocked or completed | Move through a sequence of levels |
| Transition | The moment between stages | Load next level, restart, or show victory |

## 📚 Concept Walkthrough

A beginner-friendly level system can start with three objects:

- `LevelDefinition`: stable information designed by the developer.
- `LevelAttempt`: changing information during the current play.
- `CampaignProgress`: unlocked and completed level identifiers.

This is already enough to prevent many bugs. The level definition does not need to know whether the player has completed it. The campaign progress does not need to know every wall tile. The attempt does not need to rewrite the original level.

## 💻 Code Example

```python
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
```

This example does not draw anything. That is intentional. Progression rules should be testable before they are connected to graphics.

## ⚠️ Common Mistakes

- Reusing one global `current_level` variable for level layout, attempt state, and campaign progress.
- Unlocking the next level before checking the objective.
- Forgetting that a restart should reset the attempt, not erase the campaign.
- Storing completed levels as display text instead of stable identifiers.
- Designing five levels before the first transition rule is tested.

## 💡 Reminder

Make the level definition boring and stable. Make the player's progress explicit.

## 🧼 Clean-Code Lens

- Use stable level IDs such as `"garden"` instead of relying on display titles.
- Keep level definitions immutable where practical.
- Return updated progress instead of mutating hidden global state.
- Test progression rules without needing a game window.
- Avoid putting rendering decisions into campaign logic.

## 🧪 Practice Tasks

1. Add a fourth level named `"cavern"` and unlock it after `"tower"`.
2. Add a `stars_earned` field to `LevelAttempt` and decide whether it belongs in campaign progress.
3. Write a test proving incomplete attempts do not unlock the next level.
4. Change `coin_goal` values and explain which tests should change.
5. Sketch which object should remember the player's current position.

## ✅ Knowledge Check

1. What is the difference between a level definition and campaign progress?
2. Why should completion use stable level IDs?
3. Which function decides whether the next level unlocks?
4. Why is this lesson testable without `pygame-ce`?
5. What should a restart reset, and what should it preserve?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  COMPARE: fixed design, player history, current attempt
END

CHECK 2
BEGIN
  CONSIDER: titles can change, IDs remain stable
END

CHECK 3
BEGIN
  LOOK AT: complete_level, goal check, next_order
END

CHECK 4
BEGIN
  NOTICE: pure data, unittest, no display surface
END

CHECK 5
BEGIN
  PRESERVE: unlocked, completed
  RESET: current attempt state
END
```

## 🔗 Resources

- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [pygame-ce sprite documentation](https://pyga.me/docs/ref/sprite.html)

## 🧭 Takeaways

- Level data and player progress are different responsibilities.
- A campaign can start as a small set of immutable objects and pure functions.
- Multi-level games become easier when transition rules are tested before graphics.
