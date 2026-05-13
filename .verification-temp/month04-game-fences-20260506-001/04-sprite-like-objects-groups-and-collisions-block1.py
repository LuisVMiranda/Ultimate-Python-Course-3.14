from __future__ import annotations

import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame


def make_surface(size: tuple[int, int], color: str) -> pygame.Surface:
    surface = pygame.Surface(size)
    surface.fill(color)
    return surface


class Block(pygame.sprite.Sprite):
    def __init__(self, rect: pygame.Rect, color: str) -> None:
        super().__init__()
        self.image = make_surface(rect.size, color)
        self.rect = rect.copy()


def collect_touching_coins(player: pygame.sprite.Sprite, coins: pygame.sprite.Group) -> int:
    touched = pygame.sprite.spritecollide(player, coins, dokill=True)
    return len(touched)


def blocked_by_wall(player_rect: pygame.Rect, walls: pygame.sprite.Group) -> bool:
    probe = Block(player_rect, "cyan")
    return bool(pygame.sprite.spritecollide(probe, walls, dokill=False))


class SpriteCollisionTests(unittest.TestCase):
    def setUp(self) -> None:
        pygame.init()

    def tearDown(self) -> None:
        pygame.quit()

    def test_collect_touching_coin_removes_it_from_group(self) -> None:
        player = Block(pygame.Rect(10, 10, 20, 20), "blue")
        coin = Block(pygame.Rect(18, 18, 10, 10), "gold")
        far_coin = Block(pygame.Rect(100, 100, 10, 10), "gold")
        coins = pygame.sprite.Group(coin, far_coin)

        collected = collect_touching_coins(player, coins)

        self.assertEqual(collected, 1)
        self.assertEqual(len(coins), 1)
        self.assertIn(far_coin, coins)

    def test_wall_collision_detects_overlap(self) -> None:
        walls = pygame.sprite.Group(Block(pygame.Rect(40, 40, 30, 30), "gray"))
        self.assertTrue(blocked_by_wall(pygame.Rect(45, 45, 10, 10), walls))
        self.assertFalse(blocked_by_wall(pygame.Rect(5, 5, 10, 10), walls))


if __name__ == "__main__":
    unittest.main(argv=["sprite-collision-tests"], exit=False)