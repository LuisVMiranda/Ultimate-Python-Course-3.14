# Branching Story Game Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine scenes, commands, inventory, flags, rendering, and tests.
- Build a playable terminal branching story game.
- Keep the interactive loop thin and the engine deterministic.
- Present the project as a portfolio prototype with clear scope and limits.

## 🧠 Layman Explanation

The capstone is a tiny story world with rules. The player can look around, move between scenes, collect an item, unlock a path, and reach an ending. The story can be creative, but the code should stay disciplined.

Think of the game as a small theater. Scene data builds the stage, commands are the player's lines, the state remembers props and choices, and the renderer tells the audience what changed.

> Key mental model: a branching story game is content plus a small state engine.

## 🌍 Why This Matters

A text adventure is a strong beginner portfolio project because it shows more than syntax. It shows data modeling, command parsing, user feedback, testing, and scope control.

| Capstone Part | Professional Signal |
|---|---|
| Scene map | Learner models content as data |
| Command parser | Learner validates user input |
| State update | Learner controls branching rules |
| Renderer | Learner communicates player context |
| Tests | Learner proves key paths and edge cases |
| README notes | Learner explains how to run and extend the game |

This is not an online game, not a save-file system, and not a content platform. It is a local terminal prototype using fictional story content.

## 📚 Concept Walkthrough

The capstone should have at least three scenes and one gated ending.

| Scene | Purpose | Example Commands |
|---|---|---|
| `gate` | Starting location | `look`, `north`, `take key` |
| `camp` | Item or clue location | `look`, `west`, `take lantern` |
| `archive` | Gated ending | `unlock door`, `enter` |

The engine should treat commands as text that must be normalized and checked. Never evaluate player input as Python code.

## 💻 Code Example

```python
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
```

The default command runs tests so the file is safe for automated checks and continuous integration. Use `--play` when you want the interactive terminal loop. The code is intentionally one file for teaching. A portfolio version can split it into `scenes.py`, `state.py`, `commands.py`, `rendering.py`, and `tests.py` after the learner understands the boundaries.

## ⚠️ Common Mistakes

- Growing the story before the command and state model are stable.
- Letting item names differ between scene data and command checks.
- Forgetting tests for blocked paths.
- Evaluating player input as code or shell commands.
- Claiming the project is a full game engine instead of a focused terminal prototype.

## 💡 Reminder

Capstones are stronger when they are small, tested, and honest about their scope.

## 🧼 Clean-Code Lens

- Keep scene content as data.
- Keep command parsing strict and predictable.
- Keep the interactive loop thin.
- Add tests before adding more branches.
- Use fictional content and avoid collecting player personal data.

## 🧪 Practice Tasks

1. Add a `tower` scene with one new item.
2. Add a non-winning branch that changes a story flag.
3. Add a test for trying to take an item that is not in the current scene.
4. Split the capstone into modules after all tests pass.
5. Write a short project README explaining commands, scope, and test instructions.

## ✅ Knowledge Check

1. Which data structure stores the story map?
2. Which function owns player movement?
3. Why does the capstone normalize command text?
4. What test proves the archive ending is gated?
5. Why should a portfolio description call this a terminal prototype?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  LOOK AT: SCENES, Scene, exits, items
END

CHECK 2
BEGIN
  LOOK AT: move_player, exits, scene_id
END

CHECK 3
BEGIN
  CONSIDER: whitespace, uppercase input, predictable parser
END

CHECK 4
BEGIN
  LOOK AT: test_archive_requires_key, use brass key without inventory
END

CHECK 5
BEGIN
  CONSIDER: scope honesty, local terminal, not full engine, tested rules
END
```

## 🔗 Resources

- [Official Python 3.14 argparse documentation](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 built-in types: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)

## 🧭 Takeaways

- A branching story game combines data, commands, state, rendering, and tests.
- Validated input and explicit transitions keep terminal games safe and predictable.
- A small, tested prototype is better portfolio evidence than a large unstructured story.
