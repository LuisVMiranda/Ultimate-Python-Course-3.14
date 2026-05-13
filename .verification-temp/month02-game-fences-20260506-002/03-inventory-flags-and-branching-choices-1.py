from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class PlayerState:
    scene_id: str
    inventory: frozenset[str] = frozenset()
    flags: frozenset[str] = frozenset()
    message: str = "The story waits."


def add_item(state: PlayerState, item: str) -> PlayerState:
    if item in state.inventory:
        return replace(state, message=f"You already have the {item}.")
    return replace(state, inventory=state.inventory | {item}, message=f"You take the {item}.")


def add_flag(state: PlayerState, flag: str, message: str) -> PlayerState:
    return replace(state, flags=state.flags | {flag}, message=message)


def unlock_gate(state: PlayerState) -> PlayerState:
    if "brass_key" not in state.inventory:
        return replace(state, message="The gate is locked. A brass key would help.")
    return add_flag(state, "gate_unlocked", "The brass key turns. The gate opens.")


def go_north_from_gate(state: PlayerState) -> PlayerState:
    if "gate_unlocked" not in state.flags:
        return replace(state, message="The locked gate blocks the northern path.")
    return replace(state, scene_id="garden", message="You step into the moonlit garden.")


def apply_story_command(state: PlayerState, command_text: str) -> PlayerState:
    command = command_text.strip().lower()

    if state.scene_id == "gate" and command == "take key":
        return add_item(state, "brass_key")
    if state.scene_id == "gate" and command == "unlock gate":
        return unlock_gate(state)
    if state.scene_id == "gate" and command in {"north", "go north"}:
        return go_north_from_gate(state)
    return replace(state, message="That action does not change the story.")


if __name__ == "__main__":
    state = PlayerState(scene_id="gate")
    for command in ["north", "take key", "unlock gate", "north"]:
        state = apply_story_command(state, command)
        print(f"{state.scene_id}: {state.message}")
