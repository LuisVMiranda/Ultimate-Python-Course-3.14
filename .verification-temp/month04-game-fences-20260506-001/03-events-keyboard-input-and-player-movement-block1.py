from __future__ import annotations

import unittest
from dataclasses import dataclass

import pygame


SCREEN = pygame.Rect(0, 0, 320, 180)
PLAYER_SIZE = (24, 24)
STEP = 8


@dataclass(frozen=True)
class MoveIntent:
    dx: int = 0
    dy: int = 0


def intent_from_commands(commands: set[str]) -> MoveIntent:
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
    return MoveIntent(dx=dx, dy=dy)


def apply_player_move(player: pygame.Rect, intent: MoveIntent) -> pygame.Rect:
    return player.move(intent.dx, intent.dy).clamp(SCREEN)


def commands_from_key_state(keys: pygame.key.ScancodeWrapper) -> set[str]:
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


class PlayerMovementTests(unittest.TestCase):
    def test_right_command_moves_player_right(self) -> None:
        player = pygame.Rect(20, 20, *PLAYER_SIZE)
        moved = apply_player_move(player, intent_from_commands({"right"}))
        self.assertEqual(moved.left, 28)
        self.assertEqual(moved.top, 20)

    def test_opposite_horizontal_commands_cancel_out(self) -> None:
        player = pygame.Rect(20, 20, *PLAYER_SIZE)
        moved = apply_player_move(player, intent_from_commands({"left", "right"}))
        self.assertEqual(moved.topleft, player.topleft)

    def test_player_stays_inside_screen(self) -> None:
        player = pygame.Rect(0, 0, *PLAYER_SIZE)
        moved = apply_player_move(player, intent_from_commands({"left", "up"}))
        self.assertEqual(moved.topleft, (0, 0))


if __name__ == "__main__":
    unittest.main(argv=["player-movement-tests"], exit=False)