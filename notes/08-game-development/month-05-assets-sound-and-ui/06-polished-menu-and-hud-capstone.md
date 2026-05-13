# Polished Menu and HUD Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine menu state, gameplay state, HUD text, visual assets, and sound events.
- Keep the interactive `pygame-ce` loop thin and optional.
- Test menu transitions, scoring, HUD messages, and sound-event requests.
- Present a small polished prototype honestly in a portfolio.

## 🧠 Layman Explanation

This capstone upgrades the arcade collector from "it works" to "it feels like a small game." It adds a title screen, pause flow, win screen, HUD, placeholder art, and sound-event planning.

The key is restraint. Polish should not mean a huge pile of tangled code. The project still has clear states, prepared visuals, a small update function, and tests that run without opening a window.

> Key mental model: polish is feedback plus structure, not extra chaos.

## 🌍 Why This Matters

A portfolio reviewer can learn a lot from a small polished game. They can see whether the project starts cleanly, explains controls, handles pause/restart, gives feedback, and remains testable. That matters more than having expensive art.

| Capstone Part | Professional Signal |
|---|---|
| Title menu | Player-friendly entry point |
| Pause and win screens | Clear screen flow |
| HUD | Immediate status and controls |
| Placeholder assets | Replaceable visual boundary |
| Sound events | Audio-ready architecture |
| Default tests | Automation-safe project habit |

## 📚 Concept Walkthrough

The capstone uses generated placeholder surfaces instead of external files. That keeps the lesson runnable while preserving the asset boundary. Later, the same `PreparedAssets` object can be populated from validated image and sound files.

| Layer | Responsibility |
|---|---|
| Asset preparation | Build or load reusable surfaces |
| Game rules | Move player, collect coins, request sound events |
| UI state | Title, playing, paused, won, quit |
| HUD rendering | Show score, coins, message, and controls |
| Interactive loop | Translate pygame events and draw current state |

## 💻 Code Example

```python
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
STEP = 8
FPS = 60

LEVEL_DATA = [
    "##########",
    "#P..C....#",
    "#..##....#",
    "#....C...#",
    "##########",
]


class Screen(Enum):
    TITLE = auto()
    PLAYING = auto()
    PAUSED = auto()
    WON = auto()
    QUIT = auto()


@dataclass(frozen=True)
class SoundEvent:
    key: str
    volume: float = 1.0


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


@dataclass(frozen=True)
class UiState:
    screen: Screen = Screen.TITLE
    sounds: tuple[SoundEvent, ...] = ()


@dataclass(frozen=True)
class PreparedAssets:
    player: pygame.Surface
    coin: pygame.Surface
    wall: pygame.Surface
    floor: pygame.Surface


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
    return Level((width * TILE_SIZE, len(lines) * TILE_SIZE), player_starts[0], tuple(walls), tuple(coins))


def starting_state(level: Level) -> GameState:
    return GameState(level.player_start.copy(), tuple(coin.copy() for coin in level.coins))


def make_block_surface(size: tuple[int, int], color: tuple[int, int, int]) -> pygame.Surface:
    surface = pygame.Surface(size, flags=pygame.SRCALPHA)
    surface.fill(color)
    pygame.draw.rect(surface, (18, 22, 28), surface.get_rect(), width=2)
    return surface


def prepare_placeholder_assets() -> PreparedAssets:
    player = make_block_surface((PLAYER_SIZE, PLAYER_SIZE), (84, 158, 214))
    coin = pygame.Surface((COIN_SIZE, COIN_SIZE), flags=pygame.SRCALPHA)
    pygame.draw.ellipse(coin, (246, 195, 82), coin.get_rect())
    return PreparedAssets(
        player=player,
        coin=coin,
        wall=make_block_surface((TILE_SIZE, TILE_SIZE), (91, 103, 124)),
        floor=make_block_surface((TILE_SIZE, TILE_SIZE), (38, 44, 58)),
    )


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


def update_game(level: Level, state: GameState, commands: set[str]) -> tuple[GameState, tuple[SoundEvent, ...]]:
    dx, dy = movement_from_commands(commands)
    candidate = state.player.move(dx, dy).clamp(pygame.Rect((0, 0), level.size))
    blocked = touches_any(candidate, level.walls)
    player = state.player if blocked else candidate

    remaining: list[pygame.Rect] = []
    collected = 0
    for coin in state.coins:
        if player.colliderect(coin):
            collected += 1
        else:
            remaining.append(coin)

    score = state.score + collected * 10
    sounds: list[SoundEvent] = []
    if blocked and (dx or dy):
        sounds.append(SoundEvent("blocked", 0.6))
    if collected:
        sounds.append(SoundEvent("coin", 0.9))

    if not remaining:
        message = f"You win with {score} points."
        sounds.append(SoundEvent("win", 1.0))
    elif blocked:
        message = "Blocked by wall."
    elif collected:
        message = f"Collected {collected} coin."
    else:
        message = "Collect every coin."

    return GameState(player, tuple(remaining), score, message), tuple(sounds)


def handle_ui_command(ui: UiState, command: str, level: Level) -> tuple[UiState, GameState | None]:
    if command == "quit":
        return replace(ui, screen=Screen.QUIT, sounds=(SoundEvent("click", 0.5),)), None
    if ui.screen is Screen.TITLE and command == "start":
        return UiState(Screen.PLAYING, (SoundEvent("click", 0.5),)), starting_state(level)
    if ui.screen is Screen.PLAYING and command == "pause":
        return UiState(Screen.PAUSED, (SoundEvent("pause", 0.4),)), None
    if ui.screen is Screen.PAUSED and command == "resume":
        return UiState(Screen.PLAYING, (SoundEvent("click", 0.5),)), None
    if ui.screen in {Screen.PAUSED, Screen.WON} and command == "restart":
        return UiState(Screen.PLAYING, (SoundEvent("click", 0.5),)), starting_state(level)
    return ui, None


def hud_lines(screen: Screen, state: GameState | None) -> tuple[str, str]:
    if screen is Screen.TITLE:
        return "Arcade Collector", "Enter: start | Escape: quit"
    if screen is Screen.PAUSED:
        return "Paused", "Space: resume | R: restart | Escape: quit"
    if screen is Screen.WON and state is not None:
        return "Victory", f"Final score: {state.score} | R: restart | Escape: quit"
    if state is None:
        return "Loading", "Please wait."
    return f"Score: {state.score} | Coins left: {len(state.coins)}", f"{state.message} | P: pause"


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


def draw_text(surface: pygame.Surface, font: pygame.font.Font, lines: tuple[str, str], y: int) -> None:
    for index, line in enumerate(lines):
        text = font.render(line, True, (240, 243, 246))
        surface.blit(text, (12, y + index * 24))


def draw_game(screen: pygame.Surface, font: pygame.font.Font, assets: PreparedAssets, level: Level, ui: UiState, state: GameState | None) -> None:
    screen.fill((18, 22, 28))
    if state is not None and ui.screen in {Screen.PLAYING, Screen.PAUSED, Screen.WON}:
        for row in range(level.size[1] // TILE_SIZE):
            for column in range(level.size[0] // TILE_SIZE):
                screen.blit(assets.floor, (column * TILE_SIZE, row * TILE_SIZE))
        for wall in level.walls:
            screen.blit(assets.wall, wall)
        for coin in state.coins:
            screen.blit(assets.coin, coin)
        screen.blit(assets.player, state.player)
    draw_text(screen, font, hud_lines(ui.screen, state), level.size[1] + 10)
    pygame.display.flip()


def run_game() -> None:
    pygame.init()
    level = parse_level(LEVEL_DATA)
    assets = prepare_placeholder_assets()
    screen = pygame.display.set_mode((level.size[0], level.size[1] + 64))
    pygame.display.set_caption("Polished Menu and HUD Capstone")
    font = pygame.font.Font(None, 24)
    clock = pygame.time.Clock()
    ui = UiState()
    state: GameState | None = None

    while ui.screen is not Screen.QUIT:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                ui = replace(ui, screen=Screen.QUIT)
            elif event.type == pygame.KEYDOWN:
                command = ""
                if event.key == pygame.K_RETURN:
                    command = "start"
                elif event.key == pygame.K_ESCAPE:
                    command = "quit"
                elif event.key == pygame.K_p:
                    command = "pause"
                elif event.key == pygame.K_SPACE:
                    command = "resume"
                elif event.key == pygame.K_r:
                    command = "restart"
                ui, fresh_state = handle_ui_command(ui, command, level)
                if fresh_state is not None:
                    state = fresh_state

        if ui.screen is Screen.PLAYING and state is not None:
            state, sounds = update_game(level, state, commands_from_keys(pygame.key.get_pressed()))
            if not state.coins:
                ui = UiState(Screen.WON, sounds)

        draw_game(screen, font, assets, level, ui, state)
        clock.tick(FPS)

    pygame.quit()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Play or test the polished menu and HUD capstone.")
    parser.add_argument("--play", action="store_true", help="Open the interactive pygame window.")
    return parser


class PolishedCapstoneTests(unittest.TestCase):
    def setUp(self) -> None:
        self.level = parse_level(LEVEL_DATA)

    def test_title_start_creates_game_state(self) -> None:
        ui, state = handle_ui_command(UiState(Screen.TITLE), "start", self.level)
        self.assertIs(ui.screen, Screen.PLAYING)
        self.assertIsNotNone(state)
        self.assertEqual(len(state.coins), len(self.level.coins))

    def test_pause_and_resume_do_not_replace_game_state(self) -> None:
        ui, state = handle_ui_command(UiState(Screen.PLAYING), "pause", self.level)
        self.assertIs(ui.screen, Screen.PAUSED)
        self.assertIsNone(state)
        resumed, fresh = handle_ui_command(ui, "resume", self.level)
        self.assertIs(resumed.screen, Screen.PLAYING)
        self.assertIsNone(fresh)

    def test_collecting_last_coin_requests_win_sound(self) -> None:
        coin = self.level.coins[0]
        state = GameState(player=coin.copy(), coins=(coin.copy(),), score=20)
        updated, sounds = update_game(self.level, state, set())
        self.assertEqual(updated.score, 30)
        self.assertEqual([sound.key for sound in sounds], ["coin", "win"])

    def test_hud_lines_describe_title_and_gameplay(self) -> None:
        self.assertIn("start", hud_lines(Screen.TITLE, None)[1])
        state = starting_state(self.level)
        self.assertIn("Coins left", hud_lines(Screen.PLAYING, state)[0])

    def test_placeholder_assets_have_expected_sizes(self) -> None:
        assets = prepare_placeholder_assets()
        self.assertEqual(assets.player.get_size(), (PLAYER_SIZE, PLAYER_SIZE))
        self.assertEqual(assets.wall.get_size(), (TILE_SIZE, TILE_SIZE))


if __name__ == "__main__":
    args = build_parser().parse_args()
    if args.play:
        run_game()
    else:
        unittest.main(argv=["polished-capstone-tests"], exit=False)
```

The capstone defaults to tests. The `--play` flag opens the actual window. Sound events are recorded as data in this version so the lesson stays reliable on machines without audio devices.

## ⚠️ Common Mistakes

- Adding polish by putting every feature into one large loop.
- Starting the game window during automated verification.
- Letting menu transitions discard gameplay state accidentally.
- Requiring external art or audio before the architecture is ready.
- Treating placeholder assets as final portfolio art without explaining the scope.

## 💡 Reminder

A polished beginner capstone should feel intentional and remain easy to inspect.

## 🧼 Clean-Code Lens

- Keep placeholder asset preparation behind `PreparedAssets`.
- Keep UI state explicit with `Screen`.
- Keep sound feedback as event data until the playback layer is added.
- Keep HUD strings derived from state.
- Keep the default command path non-interactive for course verification.

## 🧪 Practice Tasks

1. Add a settings screen with a muted toggle in the UI state.
2. Replace one placeholder surface with a validated local PNG.
3. Add a restart sound event and test it.
4. Add a short portfolio README that lists controls, test command, and scope.
5. Split the capstone into `assets.py`, `rules.py`, `ui.py`, `rendering.py`, and `main.py`.

## ✅ Knowledge Check

1. Why does the capstone use generated placeholder assets?
2. What keeps the capstone safe for automated verification?
3. Which function changes title, pause, win, and quit flow?
4. Why are sound events stored as data in this version?
5. What makes this prototype more polished than the Month 04 collector?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: runnable lesson, replaceable boundary, no external files required
END

CHECK 2
BEGIN
  LOOK AT: default tests, --play flag, no required audio device
END

CHECK 3
BEGIN
  USE: handle_ui_command, Screen enum, command string
END

CHECK 4
BEGIN
  WATCH: audio boundary, tests, future mixer adapter
END

CHECK 5
BEGIN
  COMPARE: title screen, pause flow, HUD, feedback, assets, sound intent
END
```

## 🔗 Resources

- [Official Python 3.14 argparse documentation](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 enum documentation](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [pygame-ce image documentation](https://pyga.me/docs/ref/image.html)
- [pygame-ce mixer documentation](https://pyga.me/docs/ref/mixer.html)
- [pygame-ce font documentation](https://pyga.me/docs/ref/font.html)

## 🧭 Takeaways

- Polish should improve feedback without destroying structure.
- Menus, HUDs, assets, and sound all need boundaries.
- A small game becomes portfolio-worthy when it is playable, testable, scoped, and honest.
