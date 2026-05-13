from __future__ import annotations

import argparse
import unittest
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Scene:
    title: str
    description: str
    exits: dict[str, str]
    items: frozenset[str] = frozenset()


@dataclass(frozen=True)
class AdventureState:
    scene_id: str = "gate"
    inventory: frozenset[str] = frozenset()
    flags: frozenset[str] = frozenset()
    message: str = "Type look, help, a direction, or quit."
    finished: bool = False
    won: bool = False


SCENES: dict[str, Scene] = {
    "gate": Scene(
        title="Old Gate",
        description="A locked gate leads north. A brass key rests under a stone.",
        exits={"east": "camp"},
        items=frozenset({"brass key"}),
    ),
    "camp": Scene(
        title="Quiet Camp",
        description="A cold campfire faces a path back west and a dark archive to the north.",
        exits={"west": "gate", "north": "archive"},
    ),
    "archive": Scene(
        title="Archive Door",
        description="A bronze archive door waits for the brass key.",
        exits={"south": "camp"},
    ),
}


HELP_TEXT = "Commands: look, inventory, take <item>, use <item>, north/east/south/west, quit."


def normalize(text: str) -> str:
    return " ".join(text.strip().lower().split())


def current_scene(state: AdventureState) -> Scene:
    return SCENES[state.scene_id]


def take_item(state: AdventureState, item: str) -> AdventureState:
    scene = current_scene(state)
    if item not in scene.items:
        return replace(state, message=f"There is no {item} to take here.")
    if item in state.inventory:
        return replace(state, message=f"You already carry the {item}.")
    return replace(state, inventory=state.inventory | {item}, message=f"You take the {item}.")


def move_player(state: AdventureState, direction: str) -> AdventureState:
    scene = current_scene(state)
    if direction not in scene.exits:
        exits = ", ".join(sorted(scene.exits)) or "none"
        return replace(state, message=f"You cannot go {direction}. Exits: {exits}.")
    return replace(state, scene_id=scene.exits[direction], message=f"You go {direction}.")


def use_item(state: AdventureState, item: str) -> AdventureState:
    if state.scene_id == "archive" and item == "brass key":
        if item not in state.inventory:
            return replace(state, message="The archive door needs a brass key.")
        return replace(
            state,
            flags=state.flags | {"archive_open"},
            finished=True,
            won=True,
            message="The archive opens. You preserve the village map and win.",
        )
    return replace(state, message=f"Using {item} does not help here.")


def apply_command(state: AdventureState, command_text: str) -> AdventureState:
    if state.finished:
        return replace(state, message="The story is already finished.")

    command = normalize(command_text)
    if command in {"quit", "exit"}:
        return replace(state, finished=True, won=False, message="You leave the story for now.")
    if command in {"help", "?"}:
        return replace(state, message=HELP_TEXT)
    if command == "look":
        return replace(state, message=current_scene(state).description)
    if command == "inventory":
        carried = ", ".join(sorted(state.inventory)) or "nothing"
        return replace(state, message=f"You carry: {carried}.")
    if command in {"north", "east", "south", "west"}:
        return move_player(state, command)
    if command.startswith("take "):
        return take_item(state, command.removeprefix("take "))
    if command.startswith("use "):
        return use_item(state, command.removeprefix("use "))
    return replace(state, message="That command is not understood.")


def render(state: AdventureState) -> str:
    scene = current_scene(state)
    exits = ", ".join(sorted(scene.exits)) or "none"
    inventory = ", ".join(sorted(state.inventory)) or "empty"
    status = "won" if state.won else "finished" if state.finished else "playing"
    return (
        f"== {scene.title} ==\n"
        f"{scene.description}\n"
        f"Exits: {exits}\n"
        f"Inventory: {inventory}\n"
        f"Status: {status}\n"
        f"{state.message}"
    )


def run_terminal_game() -> None:
    state = AdventureState()
    print(render(state))
    while not state.finished:
        state = apply_command(state, input("> "))
        print(render(state))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Play a small branching text adventure.")
    parser.add_argument("--play", action="store_true", help="Start the interactive terminal game.")
    parser.add_argument("--test", action="store_true", help="Run the built-in tests. This is the default.")
    return parser


class BranchingStoryTests(unittest.TestCase):
    def play(self, commands: list[str]) -> AdventureState:
        state = AdventureState()
        for command in commands:
            state = apply_command(state, command)
        return state

    def test_winning_path_uses_key_at_archive(self) -> None:
        state = self.play(["take brass key", "east", "north", "use brass key"])
        self.assertTrue(state.won)
        self.assertTrue(state.finished)
        self.assertIn("archive_open", state.flags)

    def test_archive_requires_key(self) -> None:
        state = self.play(["east", "north", "use brass key"])
        self.assertFalse(state.won)
        self.assertIn("needs a brass key", state.message)

    def test_invalid_command_does_not_move_player(self) -> None:
        state = self.play(["sing loudly"])
        self.assertEqual(state.scene_id, "gate")
        self.assertEqual(state.inventory, frozenset())

    def test_quit_finishes_without_winning(self) -> None:
        state = self.play(["quit"])
        self.assertTrue(state.finished)
        self.assertFalse(state.won)


if __name__ == "__main__":
    args = build_parser().parse_args()
    if args.play:
        run_terminal_game()
    else:
        unittest.main(argv=["branching-story-tests"], exit=False)
