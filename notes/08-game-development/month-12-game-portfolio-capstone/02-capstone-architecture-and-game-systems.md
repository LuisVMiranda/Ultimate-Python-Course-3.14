# Capstone Architecture And Game Systems

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Split a small game into state, input, update, render, and reporting systems.
- Explain why game architecture should protect the core rules from the display layer.
- Use dataclasses for simple game state models.
- Keep architecture flexible without over-engineering.

## 🧠 Layman Explanation

A game is easier to finish when each part has a job. The player state should not know how to draw pixels. The renderer should not decide whether a star was collected. The report writer should not move enemies. When every part does one job, bugs have fewer hiding places.

> Key mental model: separate the game rules from the screen so you can test the rules without opening the game.

## 🌍 Why This Matters

Professional games often have many specialized systems, but the beginner version can stay simple. The important habit is separation of concerns: input describes intention, update changes the world, render shows the world, and reporting records only safe summary data.

| System | Responsibility | Should avoid |
|---|---|---|
| State model | Store positions, score, health, and phase | Drawing pixels |
| Input adapter | Convert keys into movement intentions | Changing score directly |
| Update logic | Apply movement, collisions, win/loss | Reading private files |
| Renderer | Draw current state | Owning game rules |
| Report writer | Save local summary facts | Storing absolute private paths |

## 📚 Concept Walkthrough

For **Star Orchard**, the architecture can stay tiny:

| Object | Purpose | Example fields |
|---|---|---|
| `Vec2` | Coordinates | `x`, `y` |
| `Player` | Player state | `position`, `health` |
| `Star` | Collectible state | `position`, `collected` |
| `Hazard` | Enemy state | `position`, `direction` |
| `GameState` | Whole game snapshot | `score`, `phase`, entities |

The key choice is that `update_game()` receives plain data and returns changed plain data. Later, pygame can render that state, but tests can run the same rules without a window.

## 💻 Code Example

```python
from dataclasses import dataclass, replace
from enum import StrEnum


class Phase(StrEnum):
    PLAYING = "playing"
    WON = "won"
    LOST = "lost"


@dataclass(frozen=True)
class Vec2:
    x: int
    y: int


@dataclass(frozen=True)
class Player:
    position: Vec2
    health: int


@dataclass(frozen=True)
class Star:
    position: Vec2
    collected: bool = False


@dataclass(frozen=True)
class Hazard:
    position: Vec2
    direction: int


@dataclass(frozen=True)
class GameState:
    player: Player
    stars: tuple[Star, ...]
    hazard: Hazard
    score: int
    phase: Phase


def move_player(player: Player, movement: Vec2, width: int, height: int) -> Player:
    next_x = min(max(player.position.x + movement.x, 0), width - 1)
    next_y = min(max(player.position.y + movement.y, 0), height - 1)
    return replace(player, position=Vec2(next_x, next_y))


def create_start_state() -> GameState:
    return GameState(
        player=Player(position=Vec2(1, 1), health=3),
        stars=(Star(Vec2(3, 1)), Star(Vec2(4, 3)), Star(Vec2(1, 4))),
        hazard=Hazard(position=Vec2(2, 2), direction=1),
        score=0,
        phase=Phase.PLAYING,
    )


def main() -> None:
    state = create_start_state()
    moved = move_player(state.player, Vec2(2, 0), width=6, height=5)
    print({"start": state.player.position, "after": moved.position})


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Letting rendering code decide score, health, or win conditions.
- Storing everything in global variables because the first prototype is small.
- Designing an engine before one finished game exists.
- Mutating state from many places, then struggling to reproduce bugs.
- Saving raw state without deciding what should be private, public, temporary, or permanent.

## 💡 Reminder

Architecture should make the small game easier to finish. If a structure does not help testing, clarity, or release, it may be too much for this capstone.

## 🧼 Clean-Code Lens

- Keep state classes small and named after game concepts.
- Prefer pure rule functions for movement and scoring.
- Let display code read state, not own state.
- Pass bounds and options explicitly.
- Write report code as a separate boundary.

## 🧪 Practice Tasks

1. Add a `difficulty` field to a separate settings dataclass.
2. Write a function that returns `True` when all stars are collected.
3. Explain which system should handle keyboard input.
4. Sketch where a future sound system would fit.

## ✅ Knowledge Check

1. Why should the update rules be testable without pygame?
2. What is the renderer responsible for?
3. Why can global game state make bugs harder to reproduce?
4. Which system should write a privacy-aware run report?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: deterministic rules, fast tests, no display dependency
END

CHECK 2
BEGIN
  CONSIDER: draw current state, avoid rule ownership
END

CHECK 3
BEGIN
  CONSIDER: hidden mutation, unclear ownership, test setup difficulty
END

CHECK 4
BEGIN
  CONSIDER: report writer, local summary, no absolute private paths
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [pygame-ce documentation: Sprite module](https://pyga.me/docs/ref/sprite.html)

## 🧭 Takeaways

- Small games still need ownership boundaries.
- Rule code should not depend on the screen.
- Simple dataclasses can make capstone state easy to inspect and test.
