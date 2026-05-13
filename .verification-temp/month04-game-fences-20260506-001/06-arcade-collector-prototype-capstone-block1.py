from __future__ import annotations

import argparse
import os
import unittest
from dataclasses import dataclass, replace

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame


TILE_SIZE = 32
PLAYER_SIZE = 24
COIN_SIZE = 12
STEP = 8
FPS = 60

LEVEL_DATA = [
    "##########",
    "#P..C....#",
    "#..##....#",
    "#....C...#",
    "##########",
]

COLORS = {
    "background": (20, 24, 32),
    "floor": (38, 44, 58),
    "wall": (93, 105, 126),
    "player": (86, 156, 214),
    "coin": (246, 196, 83),
    "text": (236, 240, 244),
}


@dataclass(frozen=True)
class Level:
    size: tuple[int, int]
    player_start: pygame.Rect
    walls: tuple[pygame.Rect, ...]
    coins: tuple[pygame.Rect, ...]


@dataclass(frozen=True)
class GameState:
    player: pygame.Rect
    coins: tuple[pygame.Rect, ...]
    score: int = 0
    message: str = "Collect every coin."
    won: bool = False


def centered_rect(row: int, column: int, size: int) -> pygame.Rect:
    offset = (TILE_SIZE - size) // 2
    return pygame.Rect(column * TILE_SIZE + offset, row * TILE_SIZE + offset, size, size)


def tile_rect(row: int, column: int) -> pygame.Rect:
    return pygame.Rect(column * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)


def parse_level(lines: list[str]) -> Level:
    if not lines:
        raise ValueError("Level must not be empty.")

    width = len(lines[0])
    player_starts: list[pygame.Rect] = []
    walls: list[pygame.Rect] = []
    coins: list[pygame.Rect] = []

    for row, line in enumerate(lines):
        if len(line) != width:
            raise ValueError("Every level row must have the same width.")
        for column, tile in enumerate(line):
            if tile == "P":
                player_starts.append(centered_rect(row, column, PLAYER_SIZE))
            elif tile == "C":
                coins.append(centered_rect(row, column, COIN_SIZE))
            elif tile == "#":
                walls.append(tile_rect(row, column))
            elif tile != ".":
                raise ValueError(f"Unsupported level tile: {tile!r}")

    if len(player_starts) != 1:
        raise ValueError("Level must contain exactly one player start.")
    if not coins:
        raise ValueError("Level must contain at least one coin.")

    return Level(
        size=(width * TILE_SIZE, len(lines) * TILE_SIZE),
        player_start=player_starts[0],
        walls=tuple(walls),
        coins=tuple(coins),
    )


def starting_state(level: Level) -> GameState:
    return GameState(player=level.player_start.copy(), coins=tuple(coin.copy() for coin in level.coins))


def movement_from_commands(commands: set[str]) -> tuple[int, int]:
    dx = 0
    dy = 0
    if "left" in commands:
        dx -= STEP
    if "right" in commands:
        dx += STEP
    if "up" in commands:
        dy -= STEP
    if "down" in commands:
        dy += STEP
    return dx, dy


def touches_any(rect: pygame.Rect, obstacles: tuple[pygame.Rect, ...]) -> bool:
    return any(rect.colliderect(obstacle) for obstacle in obstacles)


def update_state(level: Level, state: GameState, commands: set[str]) -> GameState:
    if state.won:
        return replace(state, message="You already collected every coin.")

    dx, dy = movement_from_commands(commands)
    candidate = state.player.move(dx, dy).clamp(pygame.Rect((0, 0), level.size))
    player = state.player if touches_any(candidate, level.walls) else candidate

    remaining: list[pygame.Rect] = []
    collected = 0
    for coin in state.coins:
        if player.colliderect(coin):
            collected += 1
        else:
            remaining.append(coin)

    score = state.score + collected * 10
    won = not remaining
    if won:
        message = f"You win with {score} points."
    elif collected:
        message = f"Collected {collected} coin."
    elif dx or dy:
        message = "Keep moving."
    else:
        message = state.message

    return GameState(player=player, coins=tuple(remaining), score=score, message=message, won=won)


def commands_from_pressed_keys(keys: pygame.key.ScancodeWrapper) -> set[str]:
    commands: set[str] = set()
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        commands.add("left")
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        commands.add("right")
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        commands.add("up")
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        commands.add("down")
    return commands


def draw_game(screen: pygame.Surface, font: pygame.font.Font, level: Level, state: GameState) -> None:
    screen.fill(COLORS["background"])
    for row in range(level.size[1] // TILE_SIZE):
        for column in range(level.size[0] // TILE_SIZE):
            pygame.draw.rect(screen, COLORS["floor"], tile_rect(row, column), width=1)
    for wall in level.walls:
        pygame.draw.rect(screen, COLORS["wall"], wall)
    for coin in state.coins:
        pygame.draw.ellipse(screen, COLORS["coin"], coin)
    pygame.draw.rect(screen, COLORS["player"], state.player, border_radius=4)
    label = font.render(f"Score: {state.score} | {state.message}", True, COLORS["text"])
    screen.blit(label, (8, level.size[1] + 8))
    pygame.display.flip()


def run_game() -> None:
    pygame.init()
    level = parse_level(LEVEL_DATA)
    screen = pygame.display.set_mode((level.size[0], level.size[1] + 40))
    pygame.display.set_caption("Arcade Collector Prototype")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 24)
    state = starting_state(level)
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        state = update_state(level, state, commands_from_pressed_keys(pygame.key.get_pressed()))
        draw_game(screen, font, level, state)
        clock.tick(FPS)

    pygame.quit()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Play or test a small pygame arcade collector.")
    parser.add_argument("--play", action="store_true", help="Open the interactive pygame window.")
    parser.add_argument("--test", action="store_true", help="Run built-in tests. This is the default.")
    return parser


class ArcadeCollectorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.level = parse_level(LEVEL_DATA)

    def test_level_parser_requires_one_player(self) -> None:
        with self.assertRaises(ValueError):
            parse_level(["P.P", ".C."])

    def test_wall_blocks_player_movement(self) -> None:
        state = GameState(player=pygame.Rect(33, 33, PLAYER_SIZE, PLAYER_SIZE), coins=self.level.coins)
        blocked = update_state(self.level, state, {"left"})
        self.assertEqual(blocked.player.left, state.player.left)

    def test_coin_collection_adds_score_once(self) -> None:
        coin = self.level.coins[0]
        state = GameState(player=coin.copy(), coins=(coin.copy(),))
        collected = update_state(self.level, state, set())
        repeated = update_state(self.level, collected, set())
        self.assertEqual(collected.score, 10)
        self.assertEqual(repeated.score, 10)
        self.assertTrue(collected.won)

    def test_command_translation_uses_fixed_step(self) -> None:
        self.assertEqual(movement_from_commands({"right", "down"}), (STEP, STEP))
        self.assertEqual(movement_from_commands({"left", "right"}), (0, 0))

    def test_starting_state_copies_rectangles(self) -> None:
        state = starting_state(self.level)
        self.assertIsNot(state.player, self.level.player_start)
        self.assertEqual(len(state.coins), len(self.level.coins))


if __name__ == "__main__":
    args = build_parser().parse_args()
    if args.play:
        run_game()
    else:
        unittest.main(argv=["arcade-collector-tests"], exit=False)