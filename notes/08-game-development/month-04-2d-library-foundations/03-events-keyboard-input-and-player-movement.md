# Events, Keyboard Input, and Player Movement

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between events and current keyboard state.
- Convert player input into small movement commands.
- Keep movement rules deterministic and easy to test.
- Avoid blocking input patterns in a graphical game.

## 🧠 Layman Explanation

Terminal games ask one question and wait. Graphical games cannot wait that way because the window must keep responding. Instead of asking, "What do you type now?", the game loop keeps checking what happened since the last frame and what keys are currently held.

An event is a message: the window closed, a key went down, the mouse moved. Keyboard state is a snapshot: this key is held right now. For smooth movement, many games use keyboard state. For one-time actions like pause, menus, or quit, events are often clearer.

> Key mental model: graphical input is a stream of signals, not a single blocking question.

## 🌍 Why This Matters

Bad input handling makes games feel frozen, sticky, or unpredictable. In professional code, input is translated into simple commands before it reaches the rules. That keeps key names, hardware details, and library details away from game logic.

| Input Source | Best For | Example |
|---|---|---|
| Events | One-time actions | quit, pause, menu select |
| Keyboard state | Continuous actions | hold right to move |
| Parsed command | Testable rule input | `Move(dx=1, dy=0)` |
| Game state | Result of rules | new player rectangle |

## 📚 Concept Walkthrough

This lesson treats input as a boundary:

1. Pygame reads events or key state.
2. Boundary code converts that input into a movement vector.
3. Pure movement code applies the vector to the player rectangle.
4. Rendering draws the result.

That structure lets tests skip pygame input entirely and feed movement vectors directly.

## 💻 Code Example

```python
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
```

The tests do not press real keys. They prove the movement rules after input has been translated into commands.

## ⚠️ Common Mistakes

- Using `input()` in a pygame loop.
- Handling every key directly inside collision code.
- Moving the player differently on faster computers because frame time is ignored.
- Treating opposite keys as a special bug instead of defining a clear rule.
- Forgetting keyboard alternatives such as arrows and WASD when appropriate.

## 💡 Reminder

Keyboard code should translate input. Rule code should decide what the translated input does.

## 🧼 Clean-Code Lens

- Use a small command or intent object instead of passing raw key states everywhere.
- Keep speed constants named.
- Decide how opposite keys behave and test it.
- Clamp or validate movement at the boundary.
- Keep pause, quit, and menu actions separate from movement rules.

## 🧪 Practice Tasks

1. Add a `shift` command that doubles the movement step.
2. Add a test for simultaneous up and right movement.
3. Change opposite vertical commands so they cancel out, then test it.
4. Add support for `j`, `k`, `l`, and `i` controls.
5. Write a short note explaining why `input()` is wrong for a graphical loop.

## ✅ Knowledge Check

1. What is the difference between an event and current keyboard state?
2. Why does the example use `MoveIntent`?
3. Why do the tests avoid pressing real keys?
4. What does `clamp()` protect against?
5. Where should pause or quit handling usually live?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  COMPARE: one-time message, current held keys
END

CHECK 2
BEGIN
  CONSIDER: boundary translation, testable movement
END

CHECK 3
BEGIN
  LOOK AT: deterministic tests, no interactive dependency
END

CHECK 4
BEGIN
  WATCH: screen boundaries, leaving play area
END

CHECK 5
BEGIN
  PREFER: event handling boundary, loop control
END
```

## 🔗 Resources

- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [pygame-ce event documentation](https://pyga.me/docs/ref/event.html)
- [pygame-ce key documentation](https://pyga.me/docs/ref/key.html)
- [pygame-ce Rect documentation](https://pyga.me/docs/ref/rect.html)

## 🧭 Takeaways

- Graphical games read input continuously instead of blocking for typed input.
- Input translation keeps pygame-specific details away from game rules.
- Player movement should be deterministic enough to test without a real keyboard.
