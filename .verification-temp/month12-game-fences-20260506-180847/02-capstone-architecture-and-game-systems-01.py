from dataclasses import dataclass, replace
from enum import StrEnum


class Phase(StrEnum):
    PLAYING = "playing"
    WON = "won"
    LOST = "lost"


@dataclass(frozen=True)
class Vec2:
    x: int
    y: int


@dataclass(frozen=True)
class Player:
    position: Vec2
    health: int


@dataclass(frozen=True)
class Star:
    position: Vec2
    collected: bool = False


@dataclass(frozen=True)
class Hazard:
    position: Vec2
    direction: int


@dataclass(frozen=True)
class GameState:
    player: Player
    stars: tuple[Star, ...]
    hazard: Hazard
    score: int
    phase: Phase


def move_player(player: Player, movement: Vec2, width: int, height: int) -> Player:
    next_x = min(max(player.position.x + movement.x, 0), width - 1)
    next_y = min(max(player.position.y + movement.y, 0), height - 1)
    return replace(player, position=Vec2(next_x, next_y))


def create_start_state() -> GameState:
    return GameState(
        player=Player(position=Vec2(1, 1), health=3),
        stars=(Star(Vec2(3, 1)), Star(Vec2(4, 3)), Star(Vec2(1, 4))),
        hazard=Hazard(position=Vec2(2, 2), direction=1),
        score=0,
        phase=Phase.PLAYING,
    )


def main() -> None:
    state = create_start_state()
    moved = move_player(state.player, Vec2(2, 0), width=6, height=5)
    print({"start": state.player.position, "after": moved.position})


if __name__ == "__main__":
    main()