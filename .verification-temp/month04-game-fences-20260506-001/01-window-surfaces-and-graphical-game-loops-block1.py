from __future__ import annotations

import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame


SCREEN_SIZE = (320, 180)
BACKGROUND = "midnightblue"
PLAYER_COLOR = "gold"


def create_screen(size: tuple[int, int] = SCREEN_SIZE) -> pygame.Surface:
    pygame.init()
    return pygame.display.set_mode(size)


def draw_demo_frame(screen: pygame.Surface) -> pygame.Rect:
    screen.fill(BACKGROUND)
    player = pygame.Rect(140, 70, 40, 40)
    pygame.draw.rect(screen, PLAYER_COLOR, player)
    pygame.display.flip()
    return player


class WindowLoopTests(unittest.TestCase):
    def test_demo_frame_creates_expected_player_rect(self) -> None:
        screen = create_screen()
        try:
            player = draw_demo_frame(screen)
            self.assertEqual(screen.get_size(), SCREEN_SIZE)
            self.assertEqual(player.center, (160, 90))
        finally:
            pygame.quit()


if __name__ == "__main__":
    unittest.main(argv=["window-loop-tests"], exit=False)