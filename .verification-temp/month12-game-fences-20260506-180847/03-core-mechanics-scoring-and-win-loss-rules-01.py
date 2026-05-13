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
    damage_cooldown: int = 0


@dataclass(frozen=True)
class Star:
    position: Vec2
    collected: bool = False


@dataclass(frozen=True)
class Hazard:
    position: Vec2


@dataclass(frozen=True)
class GameState:
    player: Player
    stars: tuple[Star, ...]
    hazard: Hazard
    score: int
    phase: Phase = Phase.PLAYING


def collect_stars(state: GameState) -> GameState:
    gained = 0
    updated: list[Star] = []
    for star in state.stars:
        if not star.collected and star.position == state.player.position:
            updated.append(replace(star, collected=True))
            gained += 10
        else:
            updated.append(star)
    return replace(state, stars=tuple(updated), score=state.score + gained)


def apply_hazard_damage(state: GameState) -> GameState:
    player = state.player
    if player.damage_cooldown > 0:
        player = replace(player, damage_cooldown=player.damage_cooldown - 1)
    elif player.position == state.hazard.position:
        player = replace(player, health=player.health - 1, damage_cooldown=2)
    return replace(state, player=player)


def update_phase(state: GameState) -> GameState:
    if state.player.health <= 0:
        return replace(state, phase=Phase.LOST)
    if all(star.collected for star in state.stars):
        return replace(state, phase=Phase.WON)
    return state


def update_rules(state: GameState) -> GameState:
    if state.phase is not Phase.PLAYING:
        return state
    return update_phase(apply_hazard_damage(collect_stars(state)))


def main() -> None:
    state = GameState(
        player=Player(Vec2(1, 1), health=2),
        stars=(Star(Vec2(1, 1)),),
        hazard=Hazard(Vec2(3, 3)),
        score=0,
    )
    updated = update_rules(state)
    print({"score": updated.score, "phase": updated.phase})


if __name__ == "__main__":
    main()