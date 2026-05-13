# Rendering Story Feedback and Player Context

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Render scene descriptions, messages, exits, and inventory clearly.
- Keep rendering separate from story-rule updates.
- Use formatted text without hiding important game state.
- Avoid leaking unnecessary personal or debug information into player output.

## 🧠 Layman Explanation

Rendering means showing the player what they need to know. In a text adventure, rendering is not graphics. It is the scene title, story description, available commands, inventory summary, and last result.

Good rendering prevents players from feeling lost. It also helps developers debug because the visible output matches the current state.

> Key mental model: rendering is the player's window into state.

## 🌍 Why This Matters

Games are interactive. If the player does not know what changed, the game feels broken even when the rules are correct. Professional game UI makes state legible without dumping every internal variable.

| Output Piece | Player Benefit | Engineering Boundary |
|---|---|---|
| Scene title | Orientation | Comes from scene data |
| Description | Story context | Writer-facing content |
| Exits | Available movement | Derived from transitions |
| Inventory | Current tools | Derived from player state |
| Last message | Feedback | Set by update rules |

Rendering should not decide whether a key unlocks a gate. It should only describe the result after the rule has run.

## 📚 Concept Walkthrough

A renderer can return a string. Returning a string is easier to test than printing directly from every function.

| Renderer Habit | Why It Helps |
|---|---|
| Build output from state | Output stays consistent with rules |
| Sort inventory and exits | Tests and players see stable order |
| Keep debug fields hidden | Output stays player-focused |
| Return text | Tests can assert expected phrases |

Use plain text first. Fancy terminal color can come later, after the core renderer is trustworthy.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from textwrap import indent


@dataclass(frozen=True)
class SceneView:
    title: str
    description: str
    exits: tuple[str, ...]


@dataclass(frozen=True)
class PlayerView:
    scene: SceneView
    inventory: tuple[str, ...] = ()
    message: str = "Choose your next action."


def format_list(values: tuple[str, ...], empty_text: str) -> str:
    if not values:
        return empty_text
    return ", ".join(sorted(values))


def render_adventure(view: PlayerView) -> str:
    exits = format_list(view.scene.exits, "none")
    inventory = format_list(view.inventory, "empty")
    sections = [
        f"== {view.scene.title} ==",
        view.scene.description,
        f"Exits: {exits}",
        f"Inventory: {inventory}",
        f"Result:\n{indent(view.message, '  ')}",
    ]
    return "\n".join(sections)


if __name__ == "__main__":
    view = PlayerView(
        scene=SceneView(
            title="Archive Door",
            description="A bronze door waits under a dusty sign.",
            exits=("south", "east"),
        ),
        inventory=("brass_key",),
        message="The key fits, but the door needs one more turn.",
    )
    print(render_adventure(view))
```

The renderer receives a view model: a small object shaped for display. Larger projects often build view models from deeper game state so the renderer stays simple.

## ⚠️ Common Mistakes

- Printing from many rule functions instead of one rendering boundary.
- Forgetting to show exits, leaving players to guess commands.
- Displaying raw internal names like `gate_unlocked` as if they were story text.
- Showing secret debug data, hidden endings, or future puzzle solutions.
- Making output order random, which makes tests brittle.

## 💡 Reminder

Render what the player needs now, not every internal detail the program knows.

## 🧼 Clean-Code Lens

- Keep rendering pure: state in, string out.
- Sort unordered collections before display.
- Use player-facing labels instead of internal IDs.
- Keep secret values and debug fields out of normal output.
- Test important output phrases rather than exact decorative spacing.

## 🧪 Practice Tasks

1. Add a `Commands:` line to the renderer.
2. Change inventory output so item IDs become friendly labels.
3. Add a view where inventory is empty and confirm it says `empty`.
4. Write down which fields are safe to show players and which should stay internal.
5. Explain why the renderer should not unlock the door itself.

## ✅ Knowledge Check

1. What does rendering mean in a terminal text adventure?
2. Why is returning a string easier to test than printing directly?
3. Why should inventory and exits be sorted before display?
4. What is one example of internal state that should not be shown directly?
5. Which part of the program should decide whether a command succeeds?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: title, description, exits, inventory, feedback text
END

CHECK 2
BEGIN
  CONSIDER: assertions, no console capture, pure function
END

CHECK 3
BEGIN
  CONSIDER: stable output, player scanability, deterministic tests
END

CHECK 4
BEGIN
  EXAMPLES: secret answer, debug flag, hidden ending, internal id
END

CHECK 5
BEGIN
  LOOK AT: update rules, command handler, state transition
END
```

## 🔗 Resources

- [Official Python 3.14 textwrap documentation](https://docs.python.org/3.14/library/textwrap.html)
- [Official Python 3.14 tutorial: input and output](https://docs.python.org/3.14/tutorial/inputoutput.html)
- [Official Python 3.14 built-in types: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)

## 🧭 Takeaways

- Rendering makes game state understandable to the player.
- A renderer should display results, not decide story rules.
- Stable, focused output improves both usability and testing.
