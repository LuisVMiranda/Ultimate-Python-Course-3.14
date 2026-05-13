from __future__ import annotations

import argparse
from dataclasses import dataclass, replace
from enum import Enum, auto
import os
import unittest

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame


TILE_SIZE = 32
PLAYER_SIZE = 24
COIN_SIZE = 12
FPS = 60
STEP = 8


class ExitStatus(Enum):
    KEEP_PLAYING = auto()
    EXIT_LOCKED = auto()
    LEVEL_COMPLETE = auto()
    CAMPAIGN_COMPLETE = auto()


@dataclass(frozen=True)
class LevelDefinition:
    level_id: str
    title: str
    rows: tuple[str, ...]


@dataclass(frozen=True)
class Level:
    definition: LevelDefinition
    size: tuple[int, int]
    player_start: pygame.Rect
    exit_rect: pygame.Rect
    walls: tuple[pygame.Rect, ...]
    coins: tuple[pygame.Rect, ...]


@dataclass(frozen=True)
class GameState:
    player: pygame.Rect
    coins: tuple[pygame.Rect, ...]
    level_score: int = 0
    message: str = "Collect every coin, then reach the exit."
    exit_status: ExitStatus = ExitStatus.KEEP_PLAYING


@dataclass(frozen=True)
class CampaignState:
    levels: tuple[Level, ...]
    level_index: int
    total_score: int
    current: GameState
    complete: bool = False


@dataclass(frozen=True)
class PreparedAssets:
    floor: pygame.Surface
    wall: pygame.Surface
    player: pygame.Surface
    coin: pygame.Surface
    exit_locked: pygame.Surface
    exit_open: pygame.Surface


LEVEL_DEFINITIONS = (
    LevelDefinition(
        "garden",
        "Garden Warmup",
        (
            "##########",
            "#P..C...E#",
            "#..##....#",
            "#....C...#",
            "##########",
        ),
    ),
    LevelDefinition(
        "library",
        "Library Switchbacks",
        (
            "############",
            "#P...#....E#",
            "#.##.#.##..#",
            "#..C...C...#",
            "#....#.....#",
            "############",
        ),
    ),
    LevelDefinition(
        "tower",
        "Tower Sprint",
        (
            "############",
            "#P.C....#..#",
            "#.####..#E.#",
            "#....C.....#",
            "############",
        ),
    ),
)


def tile_rect(row: int, column: int) -> pygame.Rect:
    return pygame.Rect(column * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)


def centered_rect(row: int, column: int, size: int) -> pygame.Rect:
    offset = (TILE_SIZE - size) // 2
    return pygame.Rect(column * TILE_SIZE + offset, row * TILE_SIZE + offset, size, size)


def parse_level(definition: LevelDefinition) -> Level:
    if not definition.rows:
        raise ValueError(f"{definition.level_id} has no rows.")

    width = len(definition.rows[0])
    player_starts: list[pygame.Rect] = []
    exits: list[pygame.Rect] = []
    walls: list[pygame.Rect] = []
    coins: list[pygame.Rect] = []

    for row, line in enumerate(definition.rows):
        if len(line) != width:
            raise ValueError(f"{definition.level_id} has uneven row widths.")
        for column, tile in enumerate(line):
            if tile == "#":
                walls.append(tile_rect(row, column))
            elif tile == "P":
                player_starts.append(centered_rect(row, column, PLAYER_SIZE))
            elif tile == "C":
                coins.append(centered_rect(row, column, COIN_SIZE))
            elif tile == "E":
                exits.append(tile_rect(row, column))
            elif tile != ".":
                raise ValueError(f"{definition.level_id} has unsupported tile {tile!r}.")

    if len(player_starts) != 1:
        raise ValueError(f"{definition.level_id} must contain exactly one player start.")
    if len(exits) != 1:
        raise ValueError(f"{definition.level_id} must contain exactly one exit.")
    if not coins:
        raise ValueError(f"{definition.level_id} must contain at least one coin.")

    return Level(
        definition=definition,
        size=(width * TILE_SIZE, len(definition.rows) * TILE_SIZE),
        player_start=player_starts[0],
        exit_rect=exits[0],
        walls=tuple(walls),
        coins=tuple(coins),
    )


def load_levels(definitions: tuple[LevelDefinition, ...]) -> tuple[Level, ...]:
    level_ids = [definition.level_id for definition in definitions]
    if len(level_ids) != len(set(level_ids)):
        raise ValueError("Level IDs must be unique.")
    return tuple(parse_level(definition) for definition in definitions)


def starting_state(level: Level) -> GameState:
    return GameState(
        player=level.player_start.copy(),
        coins=tuple(coin.copy() for coin in level.coins),
    )


def starting_campaign(levels: tuple[Level, ...]) -> CampaignState:
    if not levels:
        raise ValueError("Campaign needs at least one level.")
    return CampaignState(levels=levels, level_index=0, total_score=0, current=starting_state(levels[0]))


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


def hits_any(rect: pygame.Rect, obstacles: tuple[pygame.Rect, ...]) -> bool:
    return any(rect.colliderect(obstacle) for obstacle in obstacles)


def update_level(level: Level, state: GameState, commands: set[str]) -> GameState:
    if state.exit_status in {ExitStatus.LEVEL_COMPLETE, ExitStatus.CAMPAIGN_COMPLETE}:
        return state

    dx, dy = movement_from_commands(commands)
    bounds = pygame.Rect((0, 0), level.size)
    candidate = state.player.move(dx, dy).clamp(bounds)
    blocked = hits_any(candidate, level.walls)
    player = state.player if blocked else candidate

    remaining: list[pygame.Rect] = []
    collected = 0
    for coin in state.coins:
        if player.colliderect(coin):
            collected += 1
        else:
            remaining.append(coin)

    score = state.level_score + collected * 10
    exit_status = ExitStatus.KEEP_PLAYING
    if player.colliderect(level.exit_rect):
        exit_status = ExitStatus.LEVEL_COMPLETE if not remaining else ExitStatus.EXIT_LOCKED

    if exit_status is ExitStatus.EXIT_LOCKED:
        message = f"Exit locked: collect {len(remaining)} more coin."
    elif exit_status is ExitStatus.LEVEL_COMPLETE:
        message = "Level clear. Press Enter for the next level."
    elif blocked and (dx or dy):
        message = "Blocked by wall."
    elif collected:
        message = f"Collected {collected} coin."
    else:
        message = "Collect every coin, then reach the exit."

    return GameState(player, tuple(remaining), score, message, exit_status)


def advance_campaign(campaign: CampaignState) -> CampaignState:
    current = campaign.current
    if current.exit_status is not ExitStatus.LEVEL_COMPLETE:
        return campaign

    next_score = campaign.total_score + current.level_score
    next_index = campaign.level_index + 1
    if next_index >= len(campaign.levels):
        return replace(
            campaign,
            total_score=next_score,
            current=replace(current, exit_status=ExitStatus.CAMPAIGN_COMPLETE, message=f"Campaign clear with {next_score} points."),
            complete=True,
        )

    next_level = campaign.levels[next_index]
    return CampaignState(
        levels=campaign.levels,
        level_index=next_index,
        total_score=next_score,
        current=starting_state(next_level),
    )


def restart_current_level(campaign: CampaignState) -> CampaignState:
    level = campaign.levels[campaign.level_index]
    return replace(campaign, current=starting_state(level))


def make_surface(size: tuple[int, int], color: tuple[int, int, int]) -> pygame.Surface:
    surface = pygame.Surface(size, flags=pygame.SRCALPHA)
    surface.fill(color)
    pygame.draw.rect(surface, (18, 22, 28), surface.get_rect(), width=2)
    return surface


def prepare_assets() -> PreparedAssets:
    coin = pygame.Surface((COIN_SIZE, COIN_SIZE), flags=pygame.SRCALPHA)
    pygame.draw.ellipse(coin, (244, 196, 84), coin.get_rect())
    return PreparedAssets(
        floor=make_surface((TILE_SIZE, TILE_SIZE), (38, 44, 58)),
        wall=make_surface((TILE_SIZE, TILE_SIZE), (88, 98, 118)),
        player=make_surface((PLAYER_SIZE, PLAYER_SIZE), (90, 165, 220)),
        coin=coin,
        exit_locked=make_surface((TILE_SIZE, TILE_SIZE), (126, 74, 74)),
        exit_open=make_surface((TILE_SIZE, TILE_SIZE), (72, 132, 92)),
    )


def commands_from_keys(keys: pygame.key.ScancodeWrapper) -> set[str]:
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


def hud_lines(campaign: CampaignState) -> tuple[str, str]:
    level = campaign.levels[campaign.level_index]
    score = campaign.total_score + campaign.current.level_score
    title = f"{level.definition.title} | Level {campaign.level_index + 1}/{len(campaign.levels)} | Score {score}"
    detail = f"{campaign.current.message} | Arrows/WASD move | Enter advances | R restarts | Esc quits"
    return title, detail


def draw_text(surface: pygame.Surface, font: pygame.font.Font, lines: tuple[str, str], y: int) -> None:
    for index, line in enumerate(lines):
        rendered = font.render(line, True, (240, 243, 246))
        surface.blit(rendered, (12, y + index * 24))


def draw_campaign(screen: pygame.Surface, font: pygame.font.Font, assets: PreparedAssets, campaign: CampaignState) -> None:
    level = campaign.levels[campaign.level_index]
    state = campaign.current
    screen.fill((18, 22, 28))

    for row in range(level.size[1] // TILE_SIZE):
        for column in range(level.size[0] // TILE_SIZE):
            screen.blit(assets.floor, (column * TILE_SIZE, row * TILE_SIZE))

    screen.blit(assets.exit_open if not state.coins else assets.exit_locked, level.exit_rect)
    for wall in level.walls:
        screen.blit(assets.wall, wall)
    for coin in state.coins:
        screen.blit(assets.coin, coin)
    screen.blit(assets.player, state.player)
    draw_text(screen, font, hud_lines(campaign), level.size[1] + 10)
    pygame.display.flip()


def run_game() -> None:
    pygame.init()
    levels = load_levels(LEVEL_DEFINITIONS)
    campaign = starting_campaign(levels)
    assets = prepare_assets()
    max_width = max(level.size[0] for level in levels)
    max_height = max(level.size[1] for level in levels)
    screen = pygame.display.set_mode((max_width, max_height + 64))
    pygame.display.set_caption("Multi-Level Game Capstone")
    font = pygame.font.Font(None, 24)
    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    campaign = restart_current_level(campaign)
                elif event.key == pygame.K_RETURN:
                    campaign = advance_campaign(campaign)

        if not campaign.complete:
            campaign = replace(campaign, current=update_level(campaign.levels[campaign.level_index], campaign.current, commands_from_keys(pygame.key.get_pressed())))

        draw_campaign(screen, font, assets, campaign)
        clock.tick(FPS)

    pygame.quit()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Play or test the multi-level game capstone.")
    parser.add_argument("--play", action="store_true", help="Open the interactive pygame window.")
    return parser


class MultiLevelCapstoneTests(unittest.TestCase):
    def setUp(self) -> None:
        self.levels = load_levels(LEVEL_DEFINITIONS)

    def test_all_level_definitions_are_valid(self) -> None:
        self.assertEqual(len(self.levels), 3)
        self.assertEqual(self.levels[0].definition.level_id, "garden")

    def test_duplicate_level_ids_are_rejected(self) -> None:
        duplicate = (LEVEL_DEFINITIONS[0], LEVEL_DEFINITIONS[0])
        with self.assertRaisesRegex(ValueError, "unique"):
            load_levels(duplicate)

    def test_wall_blocks_player(self) -> None:
        level = self.levels[0]
        state = starting_state(level)
        updated = update_level(level, state, {"up"})
        self.assertEqual(updated.player.topleft, state.player.topleft)
        self.assertIn("Blocked", updated.message)

    def test_coin_collection_updates_score_and_remaining_coins(self) -> None:
        level = self.levels[0]
        first_coin = level.coins[0]
        state = GameState(player=first_coin.copy(), coins=level.coins)
        updated = update_level(level, state, set())
        self.assertEqual(updated.level_score, 10)
        self.assertEqual(len(updated.coins), len(level.coins) - 1)

    def test_exit_is_locked_until_all_coins_are_collected(self) -> None:
        level = self.levels[0]
        state = GameState(player=level.exit_rect.copy(), coins=level.coins)
        updated = update_level(level, state, set())
        self.assertIs(updated.exit_status, ExitStatus.EXIT_LOCKED)

    def test_advancing_moves_to_next_level_and_carries_score(self) -> None:
        campaign = starting_campaign(self.levels)
        finished = replace(campaign.current, coins=(), level_score=20, exit_status=ExitStatus.LEVEL_COMPLETE)
        updated = advance_campaign(replace(campaign, current=finished))
        self.assertEqual(updated.level_index, 1)
        self.assertEqual(updated.total_score, 20)
        self.assertEqual(updated.current.level_score, 0)

    def test_final_level_marks_campaign_complete(self) -> None:
        campaign = CampaignState(self.levels, 2, 40, starting_state(self.levels[2]))
        finished = replace(campaign.current, coins=(), level_score=30, exit_status=ExitStatus.LEVEL_COMPLETE)
        updated = advance_campaign(replace(campaign, current=finished))
        self.assertTrue(updated.complete)
        self.assertIs(updated.current.exit_status, ExitStatus.CAMPAIGN_COMPLETE)
        self.assertEqual(updated.total_score, 70)


if __name__ == "__main__":
    args = build_parser().parse_args()
    if args.play:
        run_game()
    else:
        unittest.main(argv=["multi-level-capstone-tests"], exit=False)
