from __future__ import annotations

import unittest
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class StoryState:
    scene_id: str = "gate"
    inventory: frozenset[str] = frozenset()
    flags: frozenset[str] = frozenset()
    message: str = "Begin."
    finished: bool = False


def apply_command(state: StoryState, command_text: str) -> StoryState:
    command = command_text.strip().lower()
    if state.finished:
        return replace(state, message="The story is already complete.")
    if command == "take key" and state.scene_id == "gate":
        return replace(state, inventory=state.inventory | {"key"}, message="You take the key.")
    if command == "unlock gate" and state.scene_id == "gate":
        if "key" not in state.inventory:
            return replace(state, message="The gate remains locked.")
        return replace(state, flags=state.flags | {"gate_open"}, message="The gate opens.")
    if command in {"north", "go north"} and state.scene_id == "gate":
        if "gate_open" not in state.flags:
            return replace(state, message="The closed gate blocks the path.")
        return replace(state, scene_id="garden", finished=True, message="You reach the garden ending.")
    return replace(state, message="Nothing happens.")


def play_script(commands: list[str]) -> StoryState:
    state = StoryState()
    for command in commands:
        state = apply_command(state, command)
    return state


class StoryPathTests(unittest.TestCase):
    def test_happy_path_reaches_ending(self) -> None:
        state = play_script(["take key", "unlock gate", "north"])
        self.assertEqual(state.scene_id, "garden")
        self.assertTrue(state.finished)

    def test_gate_blocks_player_without_key(self) -> None:
        state = play_script(["north"])
        self.assertEqual(state.scene_id, "gate")
        self.assertIn("blocks", state.message)

    def test_invalid_command_does_not_change_inventory(self) -> None:
        state = play_script(["sing loudly"])
        self.assertEqual(state.inventory, frozenset())
        self.assertFalse(state.finished)


if __name__ == "__main__":
    unittest.main()
