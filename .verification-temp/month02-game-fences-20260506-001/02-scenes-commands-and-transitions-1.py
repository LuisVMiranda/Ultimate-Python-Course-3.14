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
