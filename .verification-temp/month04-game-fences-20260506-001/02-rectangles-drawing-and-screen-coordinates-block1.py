from __future__ import annotations

import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame


SCREEN = pygame.Rect(0, 0, 400, 240)


def move_inside_screen(rect: pygame.Rect, dx: int, dy: int) -> pygame.Rect:
    moved = rect.move(dx, dy)
    return moved.clamp(SCREEN)


def describe_rect(rect: pygame.Rect) -> str:
    return f"left={rect.left}, top={rect.top}, center={rect.center}"


def draw_rect_scene(screen: pygame.Surface, player: pygame.Rect, coin: pygame.Rect) -> None:
    screen.fill("black")
    pygame.draw.rect(screen, "dodgerblue", player)
    pygame.draw.rect(screen, "orange", coin)
    pygame.draw.rect(screen, "white", SCREEN, width=2)
    pygame.display.flip()


class RectangleCoordinateTests(unittest.TestCase):
    def test_move_inside_screen_clamps_to_bounds(self) -> None:
        player = pygame.Rect(370, 100, 40, 40)
        moved = move_inside_screen(player, 50, 0)
        self.assertEqual(moved.right, SCREEN.right)

    def test_rect_description_names_position_and_center(self) -> None:
        player = pygame.Rect(10, 20, 30, 40)
        self.assertIn("left=10", describe_rect(player))
        self.assertIn("center=(25, 40)", describe_rect(player))

    def test_scene_can_draw_to_dummy_surface(self) -> None:
        pygame.init()
        screen = pygame.display.set_mode(SCREEN.size)
        try:
            draw_rect_scene(screen, pygame.Rect(20, 30, 32, 32), pygame.Rect(80, 30, 16, 16))
            self.assertEqual(screen.get_size(), SCREEN.size)
        finally:
            pygame.quit()


if __name__ == "__main__":
    unittest.main(argv=["rectangle-coordinate-tests"], exit=False)