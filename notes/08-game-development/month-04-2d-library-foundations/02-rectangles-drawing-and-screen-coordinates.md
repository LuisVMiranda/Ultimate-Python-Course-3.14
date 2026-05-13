# Rectangles, Drawing, and Screen Coordinates

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how 2D screen coordinates work.
- Use `pygame.Rect` to store position and size.
- Draw simple game objects from rectangle data.
- Keep movement and rendering calculations clear enough to test.

## 🧠 Layman Explanation

A 2D game screen is like graph paper with its starting point in the top-left corner. Moving right increases `x`. Moving down increases `y`. That feels strange if you learned school graphs where `y` goes upward, but it is normal for screens because pixels are drawn from top to bottom.

A rectangle is a simple box that remembers where it is and how large it is. Many early 2D games use rectangles before artwork because rectangles make movement, boundaries, and collisions easy to understand.

> Key mental model: in screen coordinates, right means bigger `x`, and down means bigger `y`.

## 🌍 Why This Matters

Before learners use images, animation, and complex collision shapes, they need stable spatial thinking. Rectangles are used for buttons, hit boxes, platforms, pickups, menus, camera areas, and debugging overlays.

| Concept | Meaning | Game Use |
|---|---|---|
| `x` | Horizontal pixel position | Move left or right |
| `y` | Vertical pixel position | Move up or down |
| Width | Rectangle size across | Player or item size |
| Height | Rectangle size down | Wall or platform size |
| Center | Middle point | Spawn and aiming logic |
| Clamp | Keep inside boundary | Prevent leaving screen |

## 📚 Concept Walkthrough

`pygame.Rect` is useful because it gives named properties such as `.left`, `.right`, `.top`, `.bottom`, `.center`, and `.colliderect()`. That reduces arithmetic scattered through your code.

| Rect Property | Practical Meaning |
|---|---|
| `rect.topleft` | Position of the upper-left corner |
| `rect.center` | Middle of the rectangle |
| `rect.move(dx, dy)` | Return a moved copy |
| `rect.clamp(bounds)` | Return a copy kept inside bounds |
| `rect.colliderect(other)` | Check rectangle overlap |

## 💻 Code Example

```python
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
```

The movement function returns a new rectangle rather than changing a global player. That makes it easy to test and safer to reuse.

## ⚠️ Common Mistakes

- Mixing row/column thinking from terminal grids with `x`/`y` screen coordinates.
- Forgetting that bigger `y` means lower on the screen.
- Storing position in several separate variables when one rectangle would be clearer.
- Drawing based on one rectangle but checking collisions against another.
- Letting objects leave the screen because boundaries are not explicit.

## 💡 Reminder

Use rectangles as one source of truth for position, size, boundary checks, and collision checks.

## 🧼 Clean-Code Lens

- Name the screen bounds instead of repeating magic numbers.
- Let movement functions return the next rectangle.
- Keep rendering functions focused on drawing already-decided state.
- Use `clamp()` for simple screen boundaries.
- Avoid pixel-perfect tricks until the rectangle version works.

## 🧪 Practice Tasks

1. Add a wall rectangle and draw it in red.
2. Write a function that returns `True` when the player touches the coin.
3. Change movement so the player moves 8 pixels per step.
4. Add a test proving upward movement decreases `y`.
5. Add a test proving the player cannot move past the top edge.

## ✅ Knowledge Check

1. Where is `(0, 0)` on a typical pygame display?
2. What happens to `y` when a rectangle moves down?
3. Why is `pygame.Rect` better than four unrelated numbers?
4. Which method keeps a rectangle inside a larger rectangle?
5. Why should collision checks use the same rectangle that rendering uses?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  LOOK AT: top-left origin
END

CHECK 2
BEGIN
  CONSIDER: y increases downward
END

CHECK 3
BEGIN
  LOOK AT: position, size, named properties, collision helpers
END

CHECK 4
BEGIN
  LOOK AT: clamp, bounds rectangle
END

CHECK 5
BEGIN
  CONSIDER: one source of truth, visual match, fewer hidden bugs
END
```

## 🔗 Resources

- [Official Python 3.14 data model documentation](https://docs.python.org/3.14/reference/datamodel.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [pygame-ce Rect documentation](https://pyga.me/docs/ref/rect.html)
- [pygame-ce draw documentation](https://pyga.me/docs/ref/draw.html)
- [pygame-ce display documentation](https://pyga.me/docs/ref/display.html)

## 🧭 Takeaways

- Screen coordinates start in the top-left, with `x` increasing right and `y` increasing down.
- `pygame.Rect` keeps position, size, boundaries, and collision logic readable.
- Rectangle movement should be testable before it becomes animated gameplay.
