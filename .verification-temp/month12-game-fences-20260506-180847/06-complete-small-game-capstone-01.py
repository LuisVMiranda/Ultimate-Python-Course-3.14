import argparse
import json
import os
import unittest
from dataclasses import dataclass, replace
from enum import StrEnum
from pathlib import Path


CELL_SIZE = 48
GRID_WIDTH = 10
GRID_HEIGHT = 7
STAR_SCORE = 10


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
    health: int = 3
    damage_cooldown: int = 0


@dataclass(frozen=True)
class Star:
    position: Vec2
    collected: bool = False


@dataclass(frozen=True)
class Hazard:
    position: Vec2
    direction: int = 1


@dataclass(frozen=True)
class Options:
    high_contrast: bool = False
    reduced_motion: bool = False
    relaxed: bool = False


@dataclass(frozen=True)
class GameState:
    player: Player
    stars: tuple[Star, ...]
    hazard: Hazard
    score: int = 0
    phase: Phase = Phase.PLAYING
    ticks: int = 0


def start_state(options: Options | None = None) -> GameState:
    selected = options or Options()
    health = 4 if selected.relaxed else 3
    return GameState(
        player=Player(Vec2(1, 1), health=health),
        stars=(Star(Vec2(3, 1)), Star(Vec2(7, 2)), Star(Vec2(5, 5))),
        hazard=Hazard(Vec2(4, 3), direction=1),
    )


def clamp(value: int, low: int, high: int) -> int:
    return min(max(value, low), high)


def move_player(player: Player, movement: Vec2) -> Player:
    return replace(
        player,
        position=Vec2(
            clamp(player.position.x + movement.x, 0, GRID_WIDTH - 1),
            clamp(player.position.y + movement.y, 0, GRID_HEIGHT - 1),
        ),
    )


def move_hazard(hazard: Hazard, speed: int = 1) -> Hazard:
    next_x = hazard.position.x + hazard.direction * speed
    direction = hazard.direction
    if next_x < 2 or next_x > GRID_WIDTH - 3:
        direction *= -1
        next_x = hazard.position.x + direction * speed
    return replace(hazard, position=Vec2(next_x, hazard.position.y), direction=direction)


def collect_stars(state: GameState) -> GameState:
    gained = 0
    updated: list[Star] = []
    for star in state.stars:
        if not star.collected and star.position == state.player.position:
            updated.append(replace(star, collected=True))
            gained += STAR_SCORE
        else:
            updated.append(star)
    return replace(state, stars=tuple(updated), score=state.score + gained)


def apply_damage(state: GameState) -> GameState:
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


def update_game(state: GameState, movement: Vec2, options: Options) -> GameState:
    if state.phase is not Phase.PLAYING:
        return state
    speed = 1 if options.relaxed else 2
    moved_player = move_player(state.player, movement)
    moved_hazard = move_hazard(state.hazard, speed=speed)
    changed = replace(state, player=moved_player, hazard=moved_hazard, ticks=state.ticks + 1)
    return update_phase(apply_damage(collect_stars(changed)))


def safe_report(root: Path, state: GameState) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    report = {
        "game": "Star Orchard",
        "score": state.score,
        "phase": state.phase.value,
        "ticks": state.ticks,
        "absolute_paths_included": False,
    }
    path = root / "star-orchard-report.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return path


def report_is_private(report: Path, private_root: Path) -> bool:
    text = report.read_text(encoding="utf-8")
    return str(private_root) not in text and '"absolute_paths_included": false' in text.lower()


class StarOrchardTests(unittest.TestCase):
    def test_collecting_star_scores_once(self) -> None:
        state = GameState(
            player=Player(Vec2(3, 1)),
            stars=(Star(Vec2(3, 1)),),
            hazard=Hazard(Vec2(8, 3)),
        )
        once = collect_stars(state)
        twice = collect_stars(once)
        self.assertEqual(once.score, STAR_SCORE)
        self.assertEqual(twice.score, STAR_SCORE)

    def test_damage_cooldown_prevents_instant_repeat_damage(self) -> None:
        state = GameState(
            player=Player(Vec2(4, 3), health=3),
            stars=(Star(Vec2(1, 1)),),
            hazard=Hazard(Vec2(4, 3)),
        )
        first = apply_damage(state)
        second = apply_damage(first)
        self.assertEqual(first.player.health, 2)
        self.assertEqual(second.player.health, 2)

    def test_all_collected_wins(self) -> None:
        state = GameState(
            player=Player(Vec2(1, 1)),
            stars=(Star(Vec2(1, 1), collected=True),),
            hazard=Hazard(Vec2(8, 3)),
        )
        self.assertEqual(update_phase(state).phase, Phase.WON)

    def test_report_avoids_private_absolute_path(self) -> None:
        root = Path(".star-orchard-test-report")
        report = safe_report(root, start_state())
        self.assertTrue(report_is_private(report, Path.cwd()))


def movement_from_keys(keys: object) -> Vec2:
    import pygame

    dx = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(keys[pygame.K_LEFT] or keys[pygame.K_a])
    dy = int(keys[pygame.K_DOWN] or keys[pygame.K_s]) - int(keys[pygame.K_UP] or keys[pygame.K_w])
    return Vec2(dx, dy)


def draw_game(screen: object, font: object, state: GameState, options: Options) -> None:
    import pygame

    colors = {
        "background": (10, 18, 32) if not options.high_contrast else (0, 0, 0),
        "grid": (39, 52, 77) if not options.high_contrast else (80, 80, 80),
        "player": (93, 213, 255) if not options.high_contrast else (255, 255, 255),
        "star": (255, 210, 77),
        "hazard": (232, 83, 91),
        "text": (235, 239, 245),
    }
    screen.fill(colors["background"])
    for x in range(GRID_WIDTH):
        for y in range(GRID_HEIGHT):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE - 2, CELL_SIZE - 2)
            pygame.draw.rect(screen, colors["grid"], rect, 1)
    for star in state.stars:
        if not star.collected:
            center = (star.position.x * CELL_SIZE + CELL_SIZE // 2, star.position.y * CELL_SIZE + CELL_SIZE // 2)
            pygame.draw.circle(screen, colors["star"], center, 12)
    player_rect = pygame.Rect(state.player.position.x * CELL_SIZE + 8, state.player.position.y * CELL_SIZE + 8, 32, 32)
    hazard_rect = pygame.Rect(state.hazard.position.x * CELL_SIZE + 6, state.hazard.position.y * CELL_SIZE + 6, 36, 36)
    pygame.draw.rect(screen, colors["player"], player_rect, border_radius=6)
    pygame.draw.rect(screen, colors["hazard"], hazard_rect, border_radius=4)
    label = f"Score {state.score}  Health {state.player.health}  {state.phase.value.upper()}"
    screen.blit(font.render(label, True, colors["text"]), (12, GRID_HEIGHT * CELL_SIZE + 10))


def play(options: Options) -> None:
    import pygame

    pygame.init()
    screen = pygame.display.set_mode((GRID_WIDTH * CELL_SIZE, GRID_HEIGHT * CELL_SIZE + 48))
    pygame.display.set_caption("Star Orchard")
    font = pygame.font.Font(None, 28)
    clock = pygame.time.Clock()
    state = start_state(options)
    running = True
    step_delay = 0
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                state = start_state(options)
        keys = pygame.key.get_pressed()
        step_delay -= 1
        if step_delay <= 0:
            state = update_game(state, movement_from_keys(keys), options)
            step_delay = 6 if options.reduced_motion else 4
        draw_game(screen, font, state, options)
        pygame.display.flip()
        clock.tick(60)
    safe_report(Path(".star-orchard-report"), state)
    pygame.quit()


def run_tests() -> None:
    unittest.main(argv=["star_orchard_tests"], exit=False)


def run_smoke_report() -> None:
    state = start_state(Options(relaxed=True))
    for move in (Vec2(1, 0), Vec2(1, 0), Vec2(0, 0)):
        state = update_game(state, move, Options(relaxed=True))
    report = safe_report(Path(".star-orchard-smoke"), state)
    print({"report": report.name, "privacy_safe": report_is_private(report, Path.cwd())})


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Star Orchard capstone runner")
    parser.add_argument("--play", action="store_true", help="open the pygame game window")
    parser.add_argument("--test", action="store_true", help="run deterministic rule tests")
    parser.add_argument("--smoke", action="store_true", help="write a local smoke report")
    parser.add_argument("--high-contrast", action="store_true", help="use stronger display contrast")
    parser.add_argument("--reduced-motion", action="store_true", help="slow visible movement updates")
    parser.add_argument("--relaxed", action="store_true", help="use relaxed health and hazard speed")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    options = Options(
        high_contrast=args.high_contrast,
        reduced_motion=args.reduced_motion,
        relaxed=args.relaxed,
    )
    if args.test:
        run_tests()
    elif args.play:
        play(options)
    else:
        run_smoke_report()


if __name__ == "__main__":
    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    main()