# Collisions, Damage, And Player Feedback

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Detect simple rectangle collisions.
- Apply damage without draining health every frame.
- Model brief invulnerability after contact.
- Return player-facing feedback from collision rules.

## 🧠 Layman Explanation

Collision is the game asking, "Are these things touching?" Damage is the game deciding, "What should happen because they touched?" Those are related, but they are not the same job.

> Key mental model: collision detects contact; game rules decide the consequence.

## 🌍 Why This Matters

Enemy contact can feel unfair if the player loses all health in one second because the enemy overlaps them for many frames. Professional games often use invulnerability frames, knockback, warnings, sounds, or animations so the player understands what happened and has time to recover.

## 📚 Concept Walkthrough

| Rule | Purpose | Player Experience |
|---|---|---|
| Rectangle overlap | Detect contact | Enemy touch is consistent |
| Damage cooldown | Prevent repeated instant damage | Player has recovery time |
| Feedback message | Explain the event | Player knows what changed |
| Health floor | Avoid negative health | UI remains clean |

## 💻 Code Example

```python
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Box:
    left: int
    top: int
    width: int
    height: int

    @property
    def right(self) -> int:
        return self.left + self.width

    @property
    def bottom(self) -> int:
        return self.top + self.height


@dataclass(frozen=True)
class PlayerStatus:
    health: int
    invulnerable_ticks: int = 0


@dataclass(frozen=True)
class ContactResult:
    player: PlayerStatus
    message: str | None


def overlaps(left: Box, right: Box) -> bool:
    return (
        left.left < right.right
        and left.right > right.left
        and left.top < right.bottom
        and left.bottom > right.top
    )


def tick_invulnerability(player: PlayerStatus) -> PlayerStatus:
    return replace(player, invulnerable_ticks=max(0, player.invulnerable_ticks - 1))


def apply_enemy_contact(player: PlayerStatus, player_box: Box, enemy_box: Box) -> ContactResult:
    if not overlaps(player_box, enemy_box):
        return ContactResult(player=tick_invulnerability(player), message=None)
    if player.invulnerable_ticks > 0:
        return ContactResult(player=tick_invulnerability(player), message="Enemy contact blocked by recovery time.")
    damaged = PlayerStatus(health=max(0, player.health - 1), invulnerable_ticks=30)
    return ContactResult(player=damaged, message="Enemy hit! Recovery time started.")


player_box = Box(left=10, top=10, width=20, height=20)
enemy_box = Box(left=25, top=10, width=20, height=20)
status = PlayerStatus(health=3)

first = apply_enemy_contact(status, player_box, enemy_box)
second = apply_enemy_contact(first.player, player_box, enemy_box)

print(first.player, first.message)
print(second.player, second.message)
```

This pure version mirrors what `pygame.Rect` can do visually later. It teaches the rule before depending on a window.

## ⚠️ Common Mistakes

- Applying damage every frame while rectangles overlap.
- Hiding collision feedback from the player.
- Mixing collision math with sound, drawing, save files, and input.
- Allowing health to become negative.
- Trusting future loaded enemy rectangles without validating size and position.

## 💡 Reminder

Every enemy hit should be understandable, recoverable, and testable.

## 🧼 Clean-Code Lens

- Keep collision detection separate from damage consequences.
- Return a result object with both state and feedback.
- Use a health floor so UI and saves stay clean.
- Make cooldowns explicit numbers that can be tuned.

## 🧪 Practice Tasks

1. Add knockback direction to `ContactResult`.
2. Add a stronger enemy that deals two health points of damage.
3. Write a test for two boxes that only touch edges.
4. Add a message for player health reaching zero.
5. Explain where sound or animation should be triggered in a larger game.

## ✅ Knowledge Check

1. Why does collision detection not directly print or play sound?
2. What problem does `invulnerable_ticks` solve?
3. Why does the example use `max(0, player.health - 1)`?
4. What should happen when boxes touch edges but do not overlap?
5. Why should future loaded enemy sizes be validated?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: result data, enemy direction, movement system
END

TASK 2
BEGIN
  CONSIDER: damage value, health floor, tests
END

TASK 3
BEGIN
  CONSIDER: strict inequalities, right equals left, no overlap
END

TASK 4
BEGIN
  CONSIDER: health zero, game-over state, feedback priority
END

TASK 5
BEGIN
  CONSIDER: event layer, render/audio boundary, no rule side effects
END
```

## 🔗 Resources

- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python documentation: Functions](https://docs.python.org/3.14/tutorial/controlflow.html#defining-functions)
- [pygame-ce documentation: Rect](https://pyga.me/docs/ref/rect.html)
- [pygame-ce documentation: sprite collisions](https://pyga.me/docs/ref/sprite.html)

## 🧭 Takeaways

- Collision and damage are different responsibilities.
- Recovery time prevents unfair repeated hits.
- Player feedback is part of the rule design.
- Collision boundaries become safer when they are tested directly.

