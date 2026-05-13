# Sprite-Like Objects, Groups, and Collisions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a sprite represents in a 2D game.
- Use small classes to pair an image surface with a rectangle.
- Use groups to organize drawable entities.
- Detect rectangle collisions for collectibles and obstacles.

## 🧠 Layman Explanation

A sprite is a game object that can appear on the screen. It usually has a picture and a rectangle that says where that picture lives. A coin, player, wall, enemy, button, or projectile can all be represented as sprites.

At the beginner stage, the important part is not artwork. The important part is that every visible object has clear data: what it looks like, where it is, and how the game should treat it.

> Key mental model: a sprite is a visible object with a drawing surface and a position rectangle.

## 🌍 Why This Matters

As games grow, loose lists of rectangles and colors become hard to manage. Sprite-style objects help organize entities, and groups let the game update, draw, and check collisions across many objects without repeating code everywhere.

| Object | Sprite Data | Rule Concern |
|---|---|---|
| Player | Image and rect | Movement and collision |
| Coin | Image and rect | Collection and score |
| Wall | Image and rect | Blocks movement |
| Enemy | Image and rect | Damage or avoidance |

## 📚 Concept Walkthrough

`pygame.sprite.Sprite` is a base class. The conventional fields are:

| Field | Meaning |
|---|---|
| `image` | Surface to draw |
| `rect` | Position and size |
| Group | Container for sprites |
| Collision helper | Function that compares sprite rectangles |

You can also teach sprite-style architecture with ordinary dataclasses. This lesson uses pygame's sprite base because learners are now entering a real 2D library.

## 💻 Code Example

```python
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
```

The group removes collected coins only because `dokill=True` is explicit. That is a design decision, not a hidden side effect learners should ignore.

## ⚠️ Common Mistakes

- Creating sprites without a correct `image` and `rect`.
- Using sprite collision helpers before understanding rectangle overlap.
- Removing objects from a group accidentally.
- Letting sprite classes become huge containers for every game rule.
- Checking collisions against stale rectangles after movement.

## 💡 Reminder

Use sprites to organize visible objects, but keep game rules small and intentional.

## 🧼 Clean-Code Lens

- Give sprite classes one clear responsibility.
- Copy rectangles when storing them to avoid accidental shared mutation.
- Name collision functions after their rule, such as `collect_touching_coins()`.
- Use `dokill=True` only when removal is intended.
- Keep tests around group mutation because those bugs are easy to miss visually.

## 🧪 Practice Tasks

1. Add a `Hazard` sprite and a collision function named `touches_hazard()`.
2. Add a test proving two separate coins can be collected in one frame.
3. Add a wall group with three walls and test blocked movement.
4. Change `Block` so each sprite has a `kind` string.
5. Write a short explanation of when a dataclass may be enough instead of a sprite subclass.

## ✅ Knowledge Check

1. What two conventional fields does a pygame sprite need for drawing and collisions?
2. Why does `collect_touching_coins()` return a count?
3. What does `dokill=True` do in `spritecollide()`?
4. Why should sprite classes stay small?
5. What risk appears when rendering and collision use different rectangles?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  LOOK AT: image, rect
END

CHECK 2
BEGIN
  CONSIDER: scoring, feedback, test assertion
END

CHECK 3
BEGIN
  WATCH: remove collided sprites from group
END

CHECK 4
BEGIN
  PREFER: separation of responsibilities, smaller rules
END

CHECK 5
BEGIN
  CONSIDER: stale state, visual mismatch, collision bugs
END
```

## 🔗 Resources

- [Official Python 3.14 classes tutorial](https://docs.python.org/3.14/tutorial/classes.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [pygame-ce sprite documentation](https://pyga.me/docs/ref/sprite.html)
- [pygame-ce Surface documentation](https://pyga.me/docs/ref/surface.html)
- [pygame-ce Rect documentation](https://pyga.me/docs/ref/rect.html)

## 🧭 Takeaways

- Sprites organize visible objects with an image and rectangle.
- Groups help manage many entities, but group mutation must be deliberate.
- Collision functions should express clear rules such as collect, block, damage, or win.
