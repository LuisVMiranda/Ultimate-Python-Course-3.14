# Inventory, Flags, and Branching Choices

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Track inventory items with a small, testable data structure.
- Use story flags to remember important choices.
- Gate scene transitions behind clear conditions.
- Avoid global variables that make branching story logic fragile.

## 🧠 Layman Explanation

Inventory is what the player carries. Flags are sticky notes about what has happened. If the player picked up the lantern, the inventory changes. If the bridge guard has been warned, a flag changes.

Branching choices happen when the game checks those facts before deciding what comes next.

> Key mental model: inventory answers "what do you have?", while flags answer "what has happened?"

## 🌍 Why This Matters

Branching story games can feel rich with only a few facts. The engineering risk is that those facts become scattered through global variables and copied conditions. A professional-style project keeps them inside the player state.

| Story Fact | Better Storage | Why |
|---|---|---|
| Player has lantern | Inventory set | Item can be listed and checked |
| Gate was unlocked | Flag set | Event happened once |
| Player read warning | Flag set | Future dialogue can change |
| Current room | State field | Movement remains explicit |

This habit also prepares learners for quests, achievements, save files, and level unlocks later in the realm.

## 📚 Concept Walkthrough

Use sets for simple membership questions. A set answers "is this thing present?" quickly and clearly.

| Data Structure | Good Use | Example Question |
|---|---|---|
| `set[str]` inventory | Items carried | Does the player have `lantern`? |
| `set[str]` flags | Events completed | Has `gate_unlocked` happened? |
| Dataclass state | Current world facts | Which scene is active? |

Because sets are mutable, the example creates new sets when returning new state. That keeps updates predictable.

## 💻 Code Example

```python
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
```

This example uses `frozenset` because it makes each state snapshot safe from accidental changes. For beginner projects, this is a useful way to make branching behavior easier to reason about.

## ⚠️ Common Mistakes

- Using one global `has_key` variable that any function can change.
- Forgetting to prevent duplicate item pickup.
- Treating inventory and story history as the same thing.
- Unlocking a path without recording that it is unlocked.
- Creating a branch that gives no feedback when the condition fails.

## 💡 Reminder

Branching stories need memory, but the memory should live inside state, not scattered across the file.

## 🧼 Clean-Code Lens

- Use item and flag names that read clearly.
- Keep item pickup, flag changes, and movement as separate rules.
- Return helpful messages for blocked choices.
- Prefer small helper functions over one massive command handler.
- Test both the allowed branch and the blocked branch.

## 🧪 Practice Tasks

1. Add a `lantern` item in a `camp` scene.
2. Require the `lantern` before entering a `cave` scene.
3. Add a `read_note` flag that changes later feedback.
4. Write a scripted command sequence that reaches the garden.
5. Explain why `gate_unlocked` is a flag instead of an inventory item.

## ✅ Knowledge Check

1. What is the difference between inventory and flags?
2. Why does the example use `frozenset` in the state?
3. Which command creates the `gate_unlocked` flag?
4. Why should blocked choices still return a message?
5. What test would prove the player cannot go north before unlocking the gate?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: carried item, happened event, story memory
END

CHECK 2
BEGIN
  CONSIDER: immutable snapshot, predictable update, accidental mutation
END

CHECK 3
BEGIN
  LOOK AT: unlock_gate, brass_key, add_flag
END

CHECK 4
BEGIN
  CONSIDER: player feedback, fairness, debugging
END

CHECK 5
BEGIN
  SETUP: PlayerState at gate without gate_unlocked
  EXPECT: scene_id remains gate
END
```

## 🔗 Resources

- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 built-in types: set types](https://docs.python.org/3.14/library/stdtypes.html#set-types-set-frozenset)
- [Official Python 3.14 tutorial: data structures](https://docs.python.org/3.14/tutorial/datastructures.html)

## 🧭 Takeaways

- Inventory tracks what the player carries.
- Flags track what the player has caused or discovered.
- Branching choices are easier to maintain when state owns the facts.
