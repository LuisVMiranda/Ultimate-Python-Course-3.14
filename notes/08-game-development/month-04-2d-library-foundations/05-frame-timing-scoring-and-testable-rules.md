# Frame Timing, Scoring, and Testable Rules

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why frame timing matters in graphical games.
- Use delta time as a measurement of elapsed frame time.
- Keep scoring and win rules independent from rendering.
- Write tests for collection and scoring without opening a window.

## 🧠 Layman Explanation

If a player moves 5 pixels every frame, a fast computer moves the player more times per second than a slow computer. The game feels different on different machines. Delta time solves this by asking, "How much real time passed since the last frame?"

Scoring has a similar lesson. The score should not depend on drawing speed. It should depend on game events: a coin was collected, a goal was reached, a timer expired, or a penalty happened.

> Key mental model: motion may use elapsed time, but score should use game events.

## 🌍 Why This Matters

Professional games must feel consistent, readable, and fair. A small arcade prototype still benefits from honest timing and deterministic rule tests.

| Concern | Bad Habit | Better Habit |
|---|---|---|
| Movement | Pixels per frame only | Pixels per second with delta time |
| Score | Add points while overlapping forever | Add points once per collected item |
| Win condition | Check only in rendering | Check in update rules |
| Tests | Depend on a window | Test ordinary data and rectangles |

## 📚 Concept Walkthrough

In pygame, `Clock.tick(60)` can cap the loop near 60 frames per second and returns milliseconds since the previous tick. Dividing by `1000` gives seconds, often called `dt`.

For beginner projects, keep a maximum delta time so a paused or dragged window does not create a giant movement jump.

## 💻 Code Example

```python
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
```

The tests reveal a deliberate choice: large delta times are capped. That makes the beginner example safer when a window stalls.

## ⚠️ Common Mistakes

- Multiplying by raw frame count instead of elapsed time.
- Letting a huge `dt` move the player through obstacles after a pause.
- Adding score every frame while the player overlaps a coin.
- Hiding win-condition checks in the rendering function.
- Testing only by playing manually.

## 💡 Reminder

Frame timing controls feel; rule events control score.

## 🧼 Clean-Code Lens

- Name speed constants in pixels per second.
- Clamp unusually large delta times in beginner examples.
- Remove collected items so score cannot repeat accidentally.
- Return new state from rule functions when practical.
- Write tests for scoring before polishing visuals.

## 🧪 Practice Tasks

1. Add a `time_bonus` field and decide when it should be awarded.
2. Add a test proving negative delta time raises `ValueError`.
3. Change coin value from 10 to a named constant.
4. Add a penalty when the player touches a hazard.
5. Explain why score should not be updated inside `draw_score()`.

## ✅ Knowledge Check

1. What does delta time measure?
2. Why can movement based only on frame count feel different across computers?
3. Why does the example cap `dt`?
4. How does the code prevent one coin from scoring repeatedly?
5. Why should win conditions be checked in update rules?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  LOOK AT: elapsed seconds since previous frame
END

CHECK 2
BEGIN
  COMPARE: fast computer frames, slow computer frames
END

CHECK 3
BEGIN
  WATCH: pause spike, window stall, movement jump
END

CHECK 4
BEGIN
  LOOK AT: remaining coins, collected removed
END

CHECK 5
BEGIN
  PREFER: deterministic rules, rendering as display only
END
```

## 🔗 Resources

- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [pygame-ce time and Clock documentation](https://pyga.me/docs/ref/time.html)
- [pygame-ce Rect documentation](https://pyga.me/docs/ref/rect.html)

## 🧭 Takeaways

- Delta time helps movement feel consistent across frame rates.
- Score should change because of game events, not because of how often rendering runs.
- Timing, scoring, collection, and win rules can be tested without a graphical window.
