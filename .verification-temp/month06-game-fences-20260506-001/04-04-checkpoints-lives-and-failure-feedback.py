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
