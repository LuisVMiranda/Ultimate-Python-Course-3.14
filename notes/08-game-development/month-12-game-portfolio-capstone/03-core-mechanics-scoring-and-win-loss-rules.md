# Core Mechanics, Scoring, And Win/Loss Rules

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Implement collecting, scoring, hazards, and game-ending rules.
- Keep collision rules deterministic and readable.
- Explain why game fairness depends on predictable feedback.
- Write small rule functions that are easy to test.

## 🧠 Layman Explanation

Game mechanics are promises. If the player touches a star, the star should be collected every time. If the player touches a hazard, the penalty should be understandable. If the player loses, the reason should be clear. Confusing rules feel unfair even when the code is technically running.

> Key mental model: a game rule is fair when the player can predict it and the code applies it consistently.

## 🌍 Why This Matters

Scoring and win/loss rules are common sources of "almost finished" bugs. A game can look good but still feel broken if collectibles count twice, hazards hit every frame, or the win screen appears before the final goal is complete. Portfolio reviewers notice those rough edges quickly.

| Rule | Player-facing expectation | Engineering check |
|---|---|---|
| Collect star | Score increases once | A collected star cannot score again |
| Hazard hit | Health decreases clearly | Cooldown prevents instant repeated damage |
| Win | All stars collected | Phase changes to `WON` |
| Loss | Health reaches zero | Phase changes to `LOST` |

## 📚 Concept Walkthrough

The capstone uses grid-style positions because beginners can reason about them. A real pygame version can draw rectangles, but the rule layer can ask simple questions:

- Are the player and star at the same coordinate?
- Has this star already been collected?
- Is the player touching the hazard?
- Is damage allowed this frame?
- Are all stars collected?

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
    damage_cooldown: int = 0


@dataclass(frozen=True)
class Star:
    position: Vec2
    collected: bool = False


@dataclass(frozen=True)
class Hazard:
    position: Vec2


@dataclass(frozen=True)
class GameState:
    player: Player
    stars: tuple[Star, ...]
    hazard: Hazard
    score: int
    phase: Phase = Phase.PLAYING


def collect_stars(state: GameState) -> GameState:
    gained = 0
    updated: list[Star] = []
    for star in state.stars:
        if not star.collected and star.position == state.player.position:
            updated.append(replace(star, collected=True))
            gained += 10
        else:
            updated.append(star)
    return replace(state, stars=tuple(updated), score=state.score + gained)


def apply_hazard_damage(state: GameState) -> GameState:
    player = state.player
    if player.damage_cooldown > 0:
        player = replace(player, damage_cooldown=player.damage_cooldown - 1)
    elif player.position == state.hazard.position:
        player = replace(player, health=player.health - 1, damage_cooldown=2)
    return replace(state, player=player)


def update_phase(state: GameState) -> GameState:
    if state.player.health <= 0:
        return replace(state, phase=Phase.LOST)
    if all(star.collected for star in state.stars):
        return replace(state, phase=Phase.WON)
    return state


def update_rules(state: GameState) -> GameState:
    if state.phase is not Phase.PLAYING:
        return state
    return update_phase(apply_hazard_damage(collect_stars(state)))


def main() -> None:
    state = GameState(
        player=Player(Vec2(1, 1), health=2),
        stars=(Star(Vec2(1, 1)),),
        hazard=Hazard(Vec2(3, 3)),
        score=0,
    )
    updated = update_rules(state)
    print({"score": updated.score, "phase": updated.phase})


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Adding score every frame while the player stands on a collected item.
- Letting hazards drain all health instantly without cooldown or feedback.
- Checking win conditions before collection has been applied.
- Hiding game-ending state inside drawing code.
- Making random behavior impossible to reproduce during tests.

## 💡 Reminder

The player should lose because of a clear rule, not because the code applied an invisible surprise.

## 🧼 Clean-Code Lens

- Keep each rule function focused on one decision.
- Use names like `collect_stars()` and `apply_hazard_damage()` instead of vague names.
- Store cooldowns as explicit state.
- Update phase after scoring and damage are resolved.
- Test edge cases before adding more mechanics.

## 🧪 Practice Tasks

1. Change the star score from 10 points to a named constant.
2. Add a `shielded` player option that blocks one hazard hit.
3. Write a rule that awards a bonus when no health was lost.
4. Explain why `update_phase()` runs near the end of the rule pipeline.

## ✅ Knowledge Check

1. Why should collected stars not be counted again?
2. What problem does a damage cooldown solve?
3. Why is `Phase` clearer than using loose strings everywhere?
4. What edge case should be tested when the player collects the final star while standing on a hazard?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: duplicate score, fair rule, persistent collected flag
END

CHECK 2
BEGIN
  CONSIDER: repeated frames, player feedback, unfair instant loss
END

CHECK 3
BEGIN
  CONSIDER: limited valid states, readability, typo prevention
END

CHECK 4
BEGIN
  CONSIDER: operation order, health, final star, phase priority
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [pygame-ce documentation: Rect collision helpers](https://pyga.me/docs/ref/rect.html)

## 🧭 Takeaways

- Game rules should be deterministic before they become fancy.
- Scoring, damage, and phase changes need explicit order.
- Fair mechanics are readable in both code and gameplay.
