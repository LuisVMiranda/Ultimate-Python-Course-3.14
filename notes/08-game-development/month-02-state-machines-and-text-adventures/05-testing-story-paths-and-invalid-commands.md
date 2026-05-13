# Testing Story Paths and Invalid Commands

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test text-adventure rules without interactive input.
- Verify successful paths, blocked paths, and invalid commands.
- Write assertions for scene changes, flags, inventory, and messages.
- Keep test fixtures fictional, small, and privacy-safe.

## 🧠 Layman Explanation

Testing a story game is like walking through a maze with a checklist. One route should reach the garden. Another route should stay blocked until the key is found. Random typing should not crash the game.

The computer can walk those routes for you if the game rules are plain functions.

> Key mental model: test story paths as command scripts with expected state changes.

## 🌍 Why This Matters

Branching games create many paths. Manual playtesting is useful, but it is not enough. Automated tests catch regressions when a later change breaks an earlier scene.

| Test Type | Example | Risk It Catches |
|---|---|---|
| Happy path | Key, unlock, north | Main story cannot be completed |
| Blocked path | North before key | Puzzle gate does not work |
| Invalid command | `throw moon` | Bad input crashes or mutates state |
| Ending path | Reach win scene | Game never finishes |

These tests also make portfolio projects stronger because reviewers can see proof that rules were considered.

## 📚 Concept Walkthrough

A good test names the behavior, sets up a tiny state, applies commands, and checks the result.

| Step | Purpose |
|---|---|
| Arrange | Create the starting state |
| Act | Apply one command or a short script |
| Assert | Check scene, inventory, flags, and messages |

Avoid testing through `input()` when possible. Test the command handler directly, then leave the interactive loop thin.

## 💻 Code Example

```python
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
```

The test data uses fictional commands and no personal information. That matters because test fixtures often get committed and shared.

## ⚠️ Common Mistakes

- Only testing the winning path.
- Testing through the full terminal loop when rule functions are available.
- Letting invalid commands change inventory or flags.
- Using personal names, real accounts, or private notes in fixtures.
- Writing vague assertions that would pass even if the wrong scene loaded.

## 💡 Reminder

Every important branch deserves at least one test for success and one test for refusal.

## 🧼 Clean-Code Lens

- Name tests after behavior, not implementation details.
- Keep command scripts short and readable.
- Assert state changes directly.
- Include invalid-command tests for every command parser.
- Use fictional fixture text that is safe to share.

## 🧪 Practice Tasks

1. Add a test for `unlock gate` before taking the key.
2. Add a test proving commands after `finished=True` do not move the player.
3. Add a `look` command and test that it does not change inventory.
4. Write one test name that clearly describes a blocked path.
5. Explain why exact full-screen output tests can be brittle.

## ✅ Knowledge Check

1. Why should story-path tests call rule functions directly?
2. What does a happy-path test prove?
3. What should an invalid-command test verify?
4. Why should fixtures avoid personal information?
5. Which assertion proves the player reached the garden ending?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: no input mocking, direct state, faster tests
END

CHECK 2
BEGIN
  CONSIDER: required route, completion, main story path
END

CHECK 3
BEGIN
  EXPECT: no scene change, no inventory change, no unexpected finish
END

CHECK 4
BEGIN
  CONSIDER: committed files, privacy, portfolio sharing
END

CHECK 5
BEGIN
  LOOK AT: scene_id garden, finished true
END
```

## 🔗 Resources

- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 tutorial: errors and exceptions](https://docs.python.org/3.14/tutorial/errors.html)

## 🧭 Takeaways

- Text adventures are testable when rules are plain functions.
- Invalid commands are part of the design, not an afterthought.
- Fictional, minimal fixtures protect privacy and keep tests easy to review.
