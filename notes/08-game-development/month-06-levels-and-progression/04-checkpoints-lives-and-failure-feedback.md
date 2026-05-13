# Checkpoints, Lives, and Failure Feedback

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain checkpoints and lives in beginner-friendly terms.
- Reset a player attempt without deleting campaign progress.
- Give failure feedback that helps the player recover.
- Test failure rules with pure Python data.

## 🧠 Layman Explanation

A checkpoint is a saved spot inside a level. If the player makes a mistake, the game can send them back to that spot instead of restarting everything. Lives are a simple budget for mistakes.

The important detail is scope. Losing a life should not erase unlocked levels. Restarting a level should not damage the original level definition. A fair game tells the player what happened and what they can do next.

> Key mental model: failure should rewind the current attempt, not scramble the whole campaign.

## 🌍 Why This Matters

Players forgive challenge more easily than confusion. If the game sends them back to the start without explanation, it feels broken. If it says "Hit a hazard, returned to checkpoint, 2 lives left," the player understands the rule.

| Feature | Player Experience | Code Responsibility |
|---|---|---|
| Checkpoint | Safe restart position | Store a position in attempt state |
| Lives | Limited mistakes | Decrement only on failure events |
| Hazard | Risk tile or enemy contact | Detect collision or rule trigger |
| Feedback | Clear recovery message | Return a message with updated state |

## 📚 Concept Walkthrough

This lesson models checkpoints without graphics. A real `pygame-ce` version can use rectangles, but the rule is easier to learn with row/column positions:

1. The player moves.
2. If the new position is a checkpoint, update the checkpoint.
3. If the new position is a hazard, lose one life and return to checkpoint.
4. If lives reach zero, mark the attempt as failed.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass, replace
import unittest


Position = tuple[int, int]


@dataclass(frozen=True)
class LevelRules:
    start: Position
    checkpoints: frozenset[Position]
    hazards: frozenset[Position]
    max_lives: int = 3


@dataclass(frozen=True)
class AttemptState:
    position: Position
    checkpoint: Position
    lives: int
    failed: bool = False
    message: str = "Find the exit."


def start_attempt(rules: LevelRules) -> AttemptState:
    return AttemptState(position=rules.start, checkpoint=rules.start, lives=rules.max_lives)


def move_position(position: Position, command: str) -> Position:
    row, column = position
    if command == "up":
        return (row - 1, column)
    if command == "down":
        return (row + 1, column)
    if command == "left":
        return (row, column - 1)
    if command == "right":
        return (row, column + 1)
    return position


def apply_checkpoint_and_hazard(rules: LevelRules, state: AttemptState, command: str) -> AttemptState:
    if state.failed:
        return state

    next_position = move_position(state.position, command)
    checkpoint = state.checkpoint
    message = "Keep going."

    if next_position in rules.checkpoints:
        checkpoint = next_position
        message = "Checkpoint reached."

    if next_position in rules.hazards:
        remaining_lives = state.lives - 1
        if remaining_lives <= 0:
            return AttemptState(
                position=checkpoint,
                checkpoint=checkpoint,
                lives=0,
                failed=True,
                message="No lives left. Restart the level.",
            )
        return AttemptState(
            position=checkpoint,
            checkpoint=checkpoint,
            lives=remaining_lives,
            message=f"Hazard hit. Returned to checkpoint with {remaining_lives} lives left.",
        )

    return replace(state, position=next_position, checkpoint=checkpoint, message=message)


def restart_level(rules: LevelRules) -> AttemptState:
    return start_attempt(rules)


class CheckpointTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rules = LevelRules(start=(1, 1), checkpoints=frozenset({(1, 2)}), hazards=frozenset({(1, 3)}))

    def test_checkpoint_updates_recovery_position(self) -> None:
        state = start_attempt(self.rules)
        updated = apply_checkpoint_and_hazard(self.rules, state, "right")
        self.assertEqual(updated.position, (1, 2))
        self.assertEqual(updated.checkpoint, (1, 2))
        self.assertIn("Checkpoint", updated.message)

    def test_hazard_returns_to_checkpoint_and_loses_life(self) -> None:
        state = AttemptState(position=(1, 2), checkpoint=(1, 2), lives=3)
        updated = apply_checkpoint_and_hazard(self.rules, state, "right")
        self.assertEqual(updated.position, (1, 2))
        self.assertEqual(updated.lives, 2)
        self.assertIn("Hazard", updated.message)

    def test_zero_lives_marks_attempt_failed(self) -> None:
        state = AttemptState(position=(1, 2), checkpoint=(1, 2), lives=1)
        updated = apply_checkpoint_and_hazard(self.rules, state, "right")
        self.assertTrue(updated.failed)
        self.assertEqual(updated.lives, 0)

    def test_restart_creates_fresh_attempt(self) -> None:
        restarted = restart_level(self.rules)
        self.assertEqual(restarted.position, self.rules.start)
        self.assertFalse(restarted.failed)


if __name__ == "__main__":
    unittest.main()
```

The rule functions do not know about pixels. That makes them easy to test and easy to adapt later.

## ⚠️ Common Mistakes

- Letting a hazard erase unlocked campaign levels.
- Restarting from the wrong checkpoint after collecting a checkpoint.
- Decrementing lives more than once for the same failure event.
- Showing vague failure messages like "oops" instead of useful recovery feedback.
- Continuing to update movement after the attempt has already failed.

## 💡 Reminder

Failure feedback should answer three questions: what happened, what changed, and what the player can do next.

## 🧼 Clean-Code Lens

- Keep checkpoint position in attempt state.
- Keep level rules separate from player progress.
- Make failure state explicit with `failed`.
- Return new state from rule functions.
- Write tests for life boundaries, not only normal movement.

## 🧪 Practice Tasks

1. Add a `restart_count` field and increment it when the player restarts manually.
2. Add a checkpoint sound event as data returned with the updated state.
3. Prevent movement outside a known grid size.
4. Add a hazard immunity rule for the first move after respawn.
5. Write a test proving a failed attempt ignores later movement commands.

## ✅ Knowledge Check

1. What is a checkpoint in plain language?
2. Why should losing a life not erase campaign progress?
3. Which function creates a fresh attempt?
4. What should happen when lives reach zero?
5. Why is this lesson easier to test without pixel rectangles?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  DEFINE: saved recovery position inside current level
END

CHECK 2
BEGIN
  SEPARATE: attempt state, campaign state
END

CHECK 3
BEGIN
  USE: restart_level, start_attempt
END

CHECK 4
BEGIN
  EXPECT: failed true, lives zero, restart message
END

CHECK 5
BEGIN
  NOTICE: pure row-column data, deterministic tests
END
```

## 🔗 Resources

- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [pygame-ce Rect documentation](https://pyga.me/docs/ref/rect.html)

## 🧭 Takeaways

- Checkpoints and lives are attempt-level rules.
- Failure should be clear, fair, and testable.
- A restart should create a fresh attempt without corrupting campaign progress.
