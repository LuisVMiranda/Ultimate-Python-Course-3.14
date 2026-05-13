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
