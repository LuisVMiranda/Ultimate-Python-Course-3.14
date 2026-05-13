# Chase-And-Avoid Game Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine enemy states, movement, collisions, and pacing.
- Use `pygame-ce` rectangles for a small chase-and-avoid prototype.
- Keep update rules testable without opening a window.
- Run a default test suite before optional interactive play.

## 🧠 Layman Explanation

This capstone turns the enemy rules into a small playable loop. The enemy chases when close, the player avoids contact, and the rules are tested before the visual mode starts.

> Key mental model: the game window shows the result of your rules; it should not hide the rules.

## 🌍 Why This Matters

This is a bridge from "I can draw rectangles" to "I can build a small game with behavior." The same structure appears in platformers, top-down games, simulations, and interactive tools: data defines the world, rule functions update the world, and rendering displays the current state.

## 📚 Concept Walkthrough

| Piece | Responsibility | Test Strategy |
|---|---|---|
| `Actor` | Position and speed | Create fixed fixtures |
| Enemy decision | Chase or patrol | Assert next velocity |
| Collision rule | Damage and recovery | Assert health/cooldown |
| Game step | One update tick | Assert new state |

## 💻 Code Example

```python
import argparse
import os
import unittest
from dataclasses import dataclass, replace
from enum import Enum, auto

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame


class EnemyMode(Enum):
    PATROL = auto()
    CHASE = auto()


@dataclass(frozen=True)
class Actor:
    rect: pygame.Rect
    speed: int


@dataclass(frozen=True)
class GameState:
    player: Actor
    enemy: Actor
    enemy_mode: EnemyMode
    player_health: int
    invulnerable_ticks: int = 0


WORLD = pygame.Rect(0, 0, 320, 240)


def rect_center_distance(left: pygame.Rect, right: pygame.Rect) -> int:
    lx, ly = left.center
    rx, ry = right.center
    return abs(lx - rx) + abs(ly - ry)


def clamp_rect(rect: pygame.Rect, bounds: pygame.Rect) -> pygame.Rect:
    moved = rect.copy()
    moved.clamp_ip(bounds)
    return moved


def choose_enemy_mode(enemy: Actor, player: Actor) -> EnemyMode:
    if rect_center_distance(enemy.rect, player.rect) <= 110:
        return EnemyMode.CHASE
    return EnemyMode.PATROL


def enemy_velocity(enemy: Actor, player: Actor, mode: EnemyMode, patrol_direction: int) -> tuple[int, int]:
    if mode is EnemyMode.PATROL:
        return patrol_direction * enemy.speed, 0
    dx = player.rect.centerx - enemy.rect.centerx
    dy = player.rect.centery - enemy.rect.centery
    if abs(dx) >= abs(dy):
        return (enemy.speed if dx > 0 else -enemy.speed), 0
    return 0, (enemy.speed if dy > 0 else -enemy.speed)


def move_actor(actor: Actor, velocity: tuple[int, int], bounds: pygame.Rect = WORLD) -> Actor:
    moved = actor.rect.move(*velocity)
    return replace(actor, rect=clamp_rect(moved, bounds))


def apply_contact(state: GameState) -> GameState:
    recovery = max(0, state.invulnerable_ticks - 1)
    if not state.player.rect.colliderect(state.enemy.rect):
        return replace(state, invulnerable_ticks=recovery)
    if state.invulnerable_ticks > 0:
        return replace(state, invulnerable_ticks=recovery)
    return replace(state, player_health=max(0, state.player_health - 1), invulnerable_ticks=45)


def step_game(state: GameState, player_velocity: tuple[int, int], patrol_direction: int = 1) -> GameState:
    player = move_actor(state.player, player_velocity)
    mode = choose_enemy_mode(state.enemy, player)
    enemy = move_actor(state.enemy, enemy_velocity(state.enemy, player, mode, patrol_direction))
    return apply_contact(replace(state, player=player, enemy=enemy, enemy_mode=mode))


def starting_state() -> GameState:
    return GameState(
        player=Actor(pygame.Rect(40, 100, 24, 24), speed=4),
        enemy=Actor(pygame.Rect(250, 100, 24, 24), speed=3),
        enemy_mode=EnemyMode.PATROL,
        player_health=3,
    )


class ChaseAndAvoidTests(unittest.TestCase):
    def test_enemy_patrols_when_far(self) -> None:
        self.assertEqual(choose_enemy_mode(starting_state().enemy, starting_state().player), EnemyMode.PATROL)

    def test_enemy_chases_when_close(self) -> None:
        state = replace(starting_state(), enemy=Actor(pygame.Rect(90, 100, 24, 24), speed=3))
        self.assertEqual(choose_enemy_mode(state.enemy, state.player), EnemyMode.CHASE)

    def test_contact_damage_has_recovery(self) -> None:
        state = replace(starting_state(), enemy=Actor(pygame.Rect(40, 100, 24, 24), speed=3))
        first = apply_contact(state)
        second = apply_contact(first)
        self.assertEqual(first.player_health, 2)
        self.assertEqual(second.player_health, 2)

    def test_step_keeps_player_inside_world(self) -> None:
        state = starting_state()
        moved = step_game(state, player_velocity=(-999, 0))
        self.assertGreaterEqual(moved.player.rect.left, WORLD.left)


def play() -> None:
    pygame.init()
    screen = pygame.display.set_mode(WORLD.size)
    clock = pygame.time.Clock()
    state = starting_state()
    patrol_direction = 1
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        keys = pygame.key.get_pressed()
        player_velocity = (
            (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * state.player.speed,
            (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * state.player.speed,
        )
        if state.enemy.rect.right >= WORLD.right or state.enemy.rect.left <= WORLD.left:
            patrol_direction *= -1
        state = step_game(state, player_velocity, patrol_direction)
        screen.fill((18, 20, 26))
        pygame.draw.rect(screen, (80, 180, 255), state.player.rect)
        color = (255, 90, 90) if state.enemy_mode is EnemyMode.CHASE else (255, 180, 70)
        pygame.draw.rect(screen, color, state.enemy.rect)
        pygame.display.set_caption(f"Health: {state.player_health} | Enemy: {state.enemy_mode.name}")
        pygame.display.flip()
        clock.tick(60)
        if state.player_health <= 0:
            running = False
    pygame.quit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--play", action="store_true", help="open the optional pygame-ce prototype")
    args = parser.parse_args()
    if args.play:
        play()
    else:
        unittest.main(argv=["chase-and-avoid-tests"], exit=False)
```

Run the tests first. Use `--play` only when you want to open the interactive prototype.

## ⚠️ Common Mistakes

- Letting the visual loop own all enemy logic.
- Opening a game window during automated verification.
- Applying contact damage repeatedly without recovery time.
- Moving enemies outside the world rectangle.
- Loading future level or profile files without validating local paths and content.

## 💡 Reminder

A playable prototype is easier to improve when the rules are already separated and tested.

## 🧼 Clean-Code Lens

- Keep `step_game` as the central update rule.
- Keep `play` responsible for input, drawing, timing, and window events.
- Keep tests focused on rules that do not need a display.
- Keep optional local files, future assets, and profiles behind validation boundaries.

## 🧪 Practice Tasks

1. Add a collectible that increases score when the player overlaps it.
2. Add a second enemy with slower speed and a wider chase range.
3. Add a safe zone where enemies switch back to patrol.
4. Add a test for enemy clamping at the world edge.
5. Add a player-facing game-over message without changing the rule tests.

## ✅ Knowledge Check

1. Why does the capstone default to tests instead of opening a window?
2. Which function owns one tick of game-rule updates?
3. What does `pygame.Rect.colliderect` help detect?
4. Why does contact damage use invulnerability ticks?
5. What future inputs should be validated before this becomes a larger game?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: collectible rect, collision, score update, removal
END

TASK 2
BEGIN
  CONSIDER: list of enemies, speed field, chase range data
END

TASK 3
BEGIN
  CONSIDER: safe zone rect, mode decision, player feedback
END

TASK 4
BEGIN
  CONSIDER: move beyond edge, clamp_rect, assertion
END

TASK 5
BEGIN
  CONSIDER: render text, state flag, no rule side effects
END
```

## 🔗 Resources

- [Official Python documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [pygame-ce documentation: Rect](https://pyga.me/docs/ref/rect.html)
- [pygame-ce documentation: event](https://pyga.me/docs/ref/event.html)
- [pygame-ce documentation: time](https://pyga.me/docs/ref/time.html)

## 🧭 Takeaways

- The game window should display tested rules, not hide untested ones.
- `pygame.Rect` is useful for small collision prototypes.
- Contact damage needs fairness rules such as recovery time.
- Optional play mode keeps automated verification safe.

