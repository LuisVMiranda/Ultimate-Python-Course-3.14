# Scenes, Commands, and Transitions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Store text-adventure scenes as data.
- Parse simple movement commands safely.
- Move between scenes through explicit transitions.
- Keep room descriptions separate from the game loop.

## 🧠 Layman Explanation

A scene is one place or moment in the story. In a text adventure, a scene might be "forest gate," "old bridge," or "lantern room." Each scene should say what the player sees and which exits are available.

If scenes are data, the engine can be small. Instead of writing a separate block of code for every room, the game asks, "What scene am I in, and does that scene allow this command?"

> Key mental model: scenes are the map; transitions are the paths the player is allowed to take.

## 🌍 Why This Matters

Professional game projects separate content from engine behavior. Designers can adjust level data, writers can revise descriptions, and programmers can improve the movement rules without rewriting every scene by hand.

| Design Choice | Better Outcome |
|---|---|
| Scene descriptions as data | Story text is easy to review and edit |
| Exits as dictionaries | Movement rules are visible |
| Parser boundary | Raw player text cannot surprise the engine |
| Update function | Tests can verify movement without a terminal |

This lesson still uses a tiny map. The same habit later supports tile maps, level files, menus, and scripted events.

## 📚 Concept Walkthrough

A scene needs a stable identifier, a display title, a description, and allowed exits.

| Field | Meaning | Example |
|---|---|---|
| `scene_id` | Internal name | `gate` |
| `title` | Player-facing name | `Forest Gate` |
| `description` | What the player sees | `A locked gate blocks the trail.` |
| `exits` | Legal movement commands | `{"north": "bridge"}` |

Keep internal identifiers boring and predictable. Player-facing text can be richer.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Scene:
    scene_id: str
    title: str
    description: str
    exits: dict[str, str]


@dataclass(frozen=True)
class WorldState:
    scene_id: str
    message: str = "Explore the area."


SCENES: dict[str, Scene] = {
    "gate": Scene(
        scene_id="gate",
        title="Forest Gate",
        description="A mossy gate blocks a narrow trail.",
        exits={"north": "bridge"},
    ),
    "bridge": Scene(
        scene_id="bridge",
        title="Old Bridge",
        description="A wooden bridge crosses a shallow stream.",
        exits={"south": "gate", "east": "camp"},
    ),
    "camp": Scene(
        scene_id="camp",
        title="Quiet Camp",
        description="A cold campfire sits beside a folded map.",
        exits={"west": "bridge"},
    ),
}


def parse_move(text: str) -> str:
    cleaned = text.strip().lower()
    words = cleaned.split()
    if len(words) == 2 and words[0] == "go":
        return words[1]
    return cleaned


def move(state: WorldState, command_text: str, scenes: dict[str, Scene]) -> WorldState:
    scene = scenes[state.scene_id]
    direction = parse_move(command_text)
    if direction not in scene.exits:
        options = ", ".join(sorted(scene.exits))
        return WorldState(state.scene_id, f"You cannot go that way. Exits: {options}.")
    next_scene_id = scene.exits[direction]
    next_scene = scenes[next_scene_id]
    return WorldState(next_scene.scene_id, f"You go {direction} to {next_scene.title}.")


def render_scene(state: WorldState, scenes: dict[str, Scene]) -> str:
    scene = scenes[state.scene_id]
    exits = ", ".join(sorted(scene.exits))
    return f"{scene.title}\n{scene.description}\nExits: {exits}\n{state.message}"


if __name__ == "__main__":
    state = WorldState("gate")
    for command in ["look", "go north", "east", "south"]:
        state = move(state, command, SCENES)
        print(render_scene(state, SCENES))
        print("-" * 30)
```

The engine does not know story details except through the `SCENES` dictionary. That is the point: content and movement rules are visible in one place.

## ⚠️ Common Mistakes

- Using a different spelling for the same scene in different places.
- Letting a command move to a scene ID that does not exist.
- Making descriptions depend on raw input text.
- Repeating the same movement logic separately for every room.
- Showing no feedback when the player chooses a blocked direction.

## 💡 Reminder

When scene data is clear, the game becomes easier to expand without making the engine messy.

## 🧼 Clean-Code Lens

- Keep scene IDs lowercase and stable.
- Store exits as data instead of scattered branches.
- Parse commands before applying movement.
- Render available exits so players are not stuck guessing.
- Validate new scenes by checking that every exit target exists.

## 🧪 Practice Tasks

1. Add a `tower` scene east of the camp.
2. Add `go west` support from the tower back to the camp.
3. Write a helper that reports missing exit targets.
4. Change `parse_move()` so `walk north` works too.
5. Explain why the scene title and scene ID are separate values.

## ✅ Knowledge Check

1. What information belongs in scene data?
2. Why is `{"north": "bridge"}` better than a hidden movement branch?
3. What happens when a player tries an unavailable exit?
4. Why should the renderer show available exits?
5. What bug can happen when an exit points to a missing scene ID?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: id, title, description, exits
END

CHECK 2
BEGIN
  CONSIDER: visible map, less duplication, easier tests
END

CHECK 3
BEGIN
  LOOK AT: move, message, same scene_id
END

CHECK 4
BEGIN
  CONSIDER: player guidance, usability, fewer guesses
END

CHECK 5
BEGIN
  WATCH: KeyError, broken map, unreachable content
END
```

## 🔗 Resources

- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 tutorial: data structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [Official Python 3.14 tutorial: input and output](https://docs.python.org/3.14/tutorial/inputoutput.html)

## 🧭 Takeaways

- Scenes should be data that the engine can read.
- Movement should be handled through explicit transitions.
- Clear feedback turns blocked commands into learning moments instead of frustration.
