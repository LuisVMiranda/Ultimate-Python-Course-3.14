from __future__ import annotations

import unittest
from dataclasses import dataclass, replace

import pygame


SCREEN = pygame.Rect(0, 0, 480, 270)
PLAYER_SPEED = 120.0
MAX_DT = 0.05


@dataclass(frozen=True)
class GameRulesState:
    player: pygame.Rect
    coins: tuple[pygame.Rect, ...]
    score: int = 0
    won: bool = False


def clamp_delta_time(raw_dt: float) -> float:
    if raw_dt < 0:
        raise ValueError("Delta time cannot be negative.")
    return min(raw_dt, MAX_DT)


def move_player_by_seconds(player: pygame.Rect, direction_x: int, direction_y: int, dt: float) -> pygame.Rect:
    safe_dt = clamp_delta_time(dt)
    dx = round(direction_x * PLAYER_SPEED * safe_dt)
    dy = round(direction_y * PLAYER_SPEED * safe_dt)
    return player.move(dx, dy).clamp(SCREEN)


def collect_coins(state: GameRulesState) -> GameRulesState:
    remaining: list[pygame.Rect] = []
    collected = 0
    for coin in state.coins:
        if state.player.colliderect(coin):
            collected += 1
        else:
            remaining.append(coin)

    new_score = state.score + collected * 10
    return replace(state, coins=tuple(remaining), score=new_score, won=not remaining)


class TimingScoringTests(unittest.TestCase):
    def test_movement_uses_delta_time(self) -> None:
        player = pygame.Rect(10, 10, 20, 20)
        moved = move_player_by_seconds(player, 1, 0, 0.5)
        self.assertEqual(moved.left, 16)

    def test_delta_time_is_clamped(self) -> None:
        player = pygame.Rect(10, 10, 20, 20)
        moved = move_player_by_seconds(player, 1, 0, 10.0)
        self.assertEqual(moved.left, 16)

    def test_coin_scores_once_and_is_removed(self) -> None:
        state = GameRulesState(
            player=pygame.Rect(10, 10, 20, 20),
            coins=(pygame.Rect(15, 15, 8, 8), pygame.Rect(100, 100, 8, 8)),
        )
        updated = collect_coins(state)
        repeated = collect_coins(updated)
        self.assertEqual(updated.score, 10)
        self.assertEqual(repeated.score, 10)
        self.assertFalse(updated.won)

    def test_collecting_all_coins_wins(self) -> None:
        state = GameRulesState(
            player=pygame.Rect(10, 10, 20, 20),
            coins=(pygame.Rect(15, 15, 8, 8),),
        )
        self.assertTrue(collect_coins(state).won)


if __name__ == "__main__":
    unittest.main(argv=["timing-scoring-tests"], exit=False)