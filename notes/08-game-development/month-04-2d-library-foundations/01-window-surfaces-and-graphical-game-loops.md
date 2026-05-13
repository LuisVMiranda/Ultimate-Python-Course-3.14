# Window, Surfaces, and Graphical Game Loops

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a 2D game window and drawing surface are.
- Describe the event, update, render, and timing steps in a graphical game loop.
- Create a verification-safe `pygame-ce` program that can run without opening a real desktop window.
- Keep graphical setup separate from game rules.

## 🧠 Layman Explanation

A graphical game loop is like a stage crew working many times per second. One worker listens for audience signals, one moves the actors, one paints the stage, and one keeps the rhythm steady. If everyone does every job at once, the show becomes chaotic.

In `pygame-ce`, the window is where the player sees the game. A surface is a drawable area. The screen surface is the main surface connected to the window, and you can draw colors, rectangles, images, and text onto it before presenting the finished frame.

> Key mental model: a graphical frame is one cycle of listen, update, draw, and present.

## 🌍 Why This Matters

Professional 2D games, simulations, dashboards, and creative tools all depend on the same loop shape. Even when the library changes, the job stays familiar: collect input, update state, draw the current state, and avoid blocking the loop.

| Loop Step | Everyday Meaning | Professional Habit |
|---|---|---|
| Event handling | Notice what the player or OS requested | Always handle quit events |
| Update | Change the game state | Keep rules testable |
| Render | Draw the current state | Do not hide logic in drawing code |
| Timing | Control pace | Avoid loops that burn CPU |

## 📚 Concept Walkthrough

`pygame-ce` gives you building blocks, not a full game architecture. You still decide how the code is organized.

| Term | Meaning | Practical Use |
|---|---|---|
| `pygame.init()` | Starts pygame modules | Prepare display, events, and timing |
| `display.set_mode()` | Creates the main screen surface | Open a window or dummy display |
| Surface | Drawable pixel area | Screen, background, sprites, buffers |
| Event queue | Ordered player/OS messages | Quit, key presses, mouse activity |
| `display.flip()` | Presents the frame | Show drawing work onscreen |
| `Clock.tick()` | Measures and limits frame rate | Keep motion consistent |

## 💻 Code Example

This example uses SDL's dummy video driver so automated course checks can create a surface without opening a real window.

```python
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
```

The test does not prove the art is beautiful. It proves the program can initialize the graphical layer, draw one frame, and keep the rectangle where the lesson says it should be.

## ⚠️ Common Mistakes

- Forgetting to handle quit events in an interactive loop.
- Treating drawing code as the place where game rules live.
- Updating the display after every single shape instead of once per frame.
- Running a loop with no frame limit.
- Assuming automated tests should open a real desktop window.

## 💡 Reminder

The window is an output boundary. Keep important game decisions in ordinary functions that can be tested without a window.

## 🧼 Clean-Code Lens

- Put window setup in one small function.
- Keep constants for screen size and colors near the top.
- Call `pygame.quit()` when a graphical test or game session ends.
- Use a dummy video driver only for verification, not as a hidden gameplay requirement.
- Do not put `input()` inside a pygame loop; use events instead.

## 🧪 Practice Tasks

1. Change the screen size constant and adjust the player rectangle so it remains centered.
2. Add a second rectangle that represents a collectible.
3. Write a test that checks the collectible rectangle is inside the screen.
4. Add a function named `draw_background()` and call it from `draw_demo_frame()`.
5. Explain why `pygame.display.flip()` belongs near the end of the frame.

## ✅ Knowledge Check

1. What is the main job of a surface?
2. Why should a graphical game loop handle events before drawing?
3. What does `pygame.display.flip()` do?
4. Why is the dummy video driver useful for course verification?
5. Which part of the code should own game rules: drawing code or update functions?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  LOOK AT: drawable pixel area, screen surface, fill, draw
END

CHECK 2
BEGIN
  CONSIDER: quit events, keyboard requests, responsive window
END

CHECK 3
BEGIN
  LOOK AT: present completed frame, screen update
END

CHECK 4
BEGIN
  CONSIDER: automated tests, headless environment, no real window
END

CHECK 5
BEGIN
  PREFER: update functions, testable state, rendering as output
END
```

## 🔗 Resources

- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 os documentation](https://docs.python.org/3.14/library/os.html)
- [pygame-ce official quick start](https://pyga.me/docs/)
- [pygame-ce display documentation](https://pyga.me/docs/ref/display.html)
- [pygame-ce time and Clock documentation](https://pyga.me/docs/ref/time.html)

## 🧭 Takeaways

- A graphical game loop repeats event handling, updating, rendering, and timing.
- `pygame-ce` surfaces are drawing targets, while your game state should remain ordinary data.
- Verification-safe graphical examples can use a dummy display while still teaching real window concepts.
