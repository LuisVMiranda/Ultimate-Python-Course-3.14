from __future__ import annotations

from dataclasses import dataclass
import os
import unittest

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame


@dataclass(frozen=True)
class HudModel:
    score: int
    coins_left: int
    message: str
    paused: bool = False
    won: bool = False


def build_hud_model(score: int, coins_left: int, blocked: bool, paused: bool, won: bool) -> HudModel:
    if won:
        message = "All coins collected."
    elif paused:
        message = "Paused."
    elif blocked:
        message = "Blocked by wall."
    elif coins_left == 1:
        message = "One coin left."
    else:
        message = "Collect every coin."
    return HudModel(score=score, coins_left=coins_left, message=message, paused=paused, won=won)


def hud_lines(model: HudModel) -> tuple[str, str]:
    score_line = f"Score: {model.score} | Coins left: {model.coins_left}"
    if model.paused:
        hint = "Space: resume | R: restart | Esc: quit"
    elif model.won:
        hint = "R: restart | Esc: quit"
    else:
        hint = "Arrows/WASD: move | P: pause"
    return score_line, f"{model.message} | {hint}"


def render_hud(surface: pygame.Surface, model: HudModel) -> None:
    pygame.font.init()
    font = pygame.font.Font(None, 24)
    background = pygame.Rect(0, surface.get_height() - 48, surface.get_width(), 48)
    surface.fill((18, 22, 28), background)
    for index, line in enumerate(hud_lines(model)):
        text = font.render(line, True, (240, 243, 246))
        surface.blit(text, (12, surface.get_height() - 42 + index * 22))


class HudTests(unittest.TestCase):
    def test_hud_message_prioritizes_win(self) -> None:
        model = build_hud_model(score=30, coins_left=0, blocked=True, paused=True, won=True)
        self.assertEqual(model.message, "All coins collected.")

    def test_hud_message_reports_blocked_movement(self) -> None:
        model = build_hud_model(score=10, coins_left=2, blocked=True, paused=False, won=False)
        self.assertEqual(model.message, "Blocked by wall.")

    def test_hud_lines_change_for_pause(self) -> None:
        model = build_hud_model(score=10, coins_left=2, blocked=False, paused=True, won=False)
        self.assertIn("resume", hud_lines(model)[1])

    def test_render_hud_draws_without_opening_a_window(self) -> None:
        surface = pygame.Surface((360, 160))
        render_hud(surface, HudModel(score=5, coins_left=3, message="Collect every coin."))
        self.assertEqual(surface.get_size(), (360, 160))


if __name__ == "__main__":
    unittest.main()
