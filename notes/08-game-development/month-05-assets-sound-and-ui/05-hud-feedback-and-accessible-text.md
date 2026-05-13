# HUD Feedback and Accessible Text

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a HUD does in a game.
- Build a small HUD model for score, goal progress, and messages.
- Render readable text onto a `pygame.Surface`.
- Test HUD message decisions without manual visual inspection.

## 🧠 Layman Explanation

HUD means heads-up display. It is the information layer that stays near the game action: score, health, coins remaining, timer, current objective, or a short message.

A good HUD answers the player's next question before frustration starts. "How many coins are left?" "Did that wall block me?" "Did I win?" The HUD should be readable, stable, and honest. It should not cover the playfield or jump around every time the score changes.

> Key mental model: the HUD turns game state into clear player-facing feedback.

## 🌍 Why This Matters

Game UI is not only art. It affects usability and accessibility. Text that is too small, low contrast, or constantly moving can make a prototype feel worse than its mechanics deserve. Even in a beginner project, readable feedback is a professional signal.

| HUD Element | Player Question It Answers |
|---|---|
| Score | How well am I doing? |
| Coins left | What remains? |
| Message | What just happened? |
| Controls hint | What can I do now? |
| Win text | Did I complete the goal? |

## 📚 Concept Walkthrough

The example separates a `HudModel` from rendering. The model is pure data and easy to test. The rendering function uses `pygame.font.Font` to draw onto a surface, but the decision about which message to show stays outside the drawing details.

| Term | Plain Meaning | Practical Use |
|---|---|---|
| HUD model | Text-worthy game state | score and message |
| Rendered text | A surface made from font glyphs | label on screen |
| Contrast | Difference between text and background | readability |
| Stable placement | Text stays in expected positions | player scanning |

## 💻 Code Example

```python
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
```

Rendering to an off-screen surface is useful for lessons and tests. It proves the drawing function can run without opening an interactive display, while still teaching real `pygame-ce` text rendering.

## ⚠️ Common Mistakes

- Drawing HUD text directly from scattered global variables.
- Letting low-contrast text blend into the background.
- Recomputing fonts every frame in larger projects without need.
- Placing HUD text over important gameplay space.
- Showing stale messages after pause or win states.

## 💡 Reminder

HUD design is communication. Keep the message short, visible, and tied to current state.

## 🧼 Clean-Code Lens

- Use a HUD model instead of many separate text variables.
- Keep message priority explicit.
- Reserve predictable screen space for HUD text.
- Use readable colors and avoid tiny text.
- Render from state; do not let rendering change state.

## 🧪 Practice Tasks

1. Add a timer line to `HudModel`.
2. Add a warning message when only ten seconds remain.
3. Change `hud_lines()` so beginner controls can be hidden in an advanced mode.
4. Add a test for the one-coin-left message.
5. Sketch where the HUD should live in a 640 by 480 game window.

## ✅ Knowledge Check

1. What does HUD stand for?
2. Why does `build_hud_model()` prioritize the win message over blocked movement?
3. Why is rendering to an off-screen surface useful in tests?
4. What makes HUD text more accessible?
5. Why should rendering not change the game state?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  DEFINE: heads-up display, player-facing information layer
END

CHECK 2
BEGIN
  CONSIDER: final state, most important player feedback
END

CHECK 3
BEGIN
  WATCH: no window, automated verification, drawing function smoke
END

CHECK 4
BEGIN
  INCLUDE: contrast, size, stable placement, short wording
END

CHECK 5
BEGIN
  SEPARATE: state update, visual output, predictable tests
END
```

## 🔗 Resources

- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [pygame-ce font documentation](https://pyga.me/docs/ref/font.html)
- [pygame-ce Surface documentation](https://pyga.me/docs/ref/surface.html)

## 🧭 Takeaways

- A HUD should answer the player's immediate questions.
- HUD message rules are testable before they are drawn.
- Readability and stable placement are part of professional polish.
