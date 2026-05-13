# Enemy State Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain enemy state in everyday language.
- Represent enemy behavior with a small `Enum`.
- Choose an enemy state from distance and danger signals.
- Keep enemy decisions readable enough to test.

## 🧠 Layman Explanation

An enemy is not thinking like a person. It is following a small rule card. The rule card might say, "walk your route," "chase the player," "back away," or "pause after being hit."

> Key mental model: simple AI is usually a clear set of states plus rules for switching between them.

## 🌍 Why This Matters

Professional gameplay code often fails when behavior is scattered across the render loop. If one enemy decision lives in keyboard code, another in drawing code, and another in collision code, the game becomes hard to tune. State names give the team a shared vocabulary: designers, testers, and programmers can discuss "chase range" or "stunned duration" without reading every line of code.

## 📚 Concept Walkthrough

| State | Plain Meaning | Common Trigger |
|---|---|---|
| `PATROL` | Follow a calm route | Player is far away |
| `CHASE` | Move toward the player | Player is close and visible |
| `FLEE` | Move away to recover | Enemy health is low |
| `STUNNED` | Pause briefly | Enemy was hit or blocked |

## 💻 Code Example

```python
from dataclasses import dataclass
from enum import Enum, auto


class EnemyState(Enum):
    PATROL = auto()
    CHASE = auto()
    FLEE = auto()
    STUNNED = auto()


@dataclass(frozen=True)
class EnemySignals:
    distance_to_player: int
    can_see_player: bool
    health: int
    stun_ticks_left: int = 0


def choose_enemy_state(signals: EnemySignals) -> EnemyState:
    if signals.stun_ticks_left > 0:
        return EnemyState.STUNNED
    if signals.health <= 2:
        return EnemyState.FLEE
    if signals.can_see_player and signals.distance_to_player <= 5:
        return EnemyState.CHASE
    return EnemyState.PATROL


def describe_state(state: EnemyState) -> str:
    descriptions = {
        EnemyState.PATROL: "following a safe route",
        EnemyState.CHASE: "pressuring the player",
        EnemyState.FLEE: "creating distance to recover",
        EnemyState.STUNNED: "waiting before acting again",
    }
    return descriptions[state]


examples = [
    EnemySignals(distance_to_player=8, can_see_player=True, health=5),
    EnemySignals(distance_to_player=3, can_see_player=True, health=5),
    EnemySignals(distance_to_player=3, can_see_player=True, health=1),
]

for signals in examples:
    state = choose_enemy_state(signals)
    print(f"{state.name}: {describe_state(state)}")
```

This example does not draw anything. That is intentional. The decision is pure game logic, so you can test it before plugging it into a visual loop.

## ⚠️ Common Mistakes

- Treating AI as magic instead of explicit rules.
- Letting one enemy function handle input, decisions, movement, drawing, and sound.
- Switching states without naming the reason.
- Making every enemy check every expensive condition every frame.
- Forgetting that future level files and profiles are boundary inputs.

## 💡 Reminder

Name the enemy state before you tune the enemy personality.

## 🧼 Clean-Code Lens

- Keep signals small and explicit.
- Use an `Enum` when states have a limited known set.
- Put state-switching rules in one function.
- Return data from the decision function instead of printing or drawing inside it.

## 🧪 Practice Tasks

1. Add an `ALERT` state for enemies that heard the player but cannot see them.
2. Add a `has_patrol_route` signal and keep route-less enemies idle.
3. Write a table of three state transitions for a guard enemy.
4. Explain why `STUNNED` is checked before `CHASE`.
5. Sketch how a boss enemy could reuse the same idea with different state names.

## ✅ Knowledge Check

1. Why is enemy state useful before graphics are involved?
2. What does `Enum` protect compared with plain strings?
3. Why does the example return `FLEE` before checking chase range?
4. What would make this state function hard to test?
5. Which part of this example should rendering code call?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: heard_player, visibility, transition priority
END

TASK 2
BEGIN
  CONSIDER: route presence, PATROL fallback, IDLE option
END

TASK 3
BEGIN
  CONSIDER: trigger, old state, new state, player feedback
END

TASK 4
BEGIN
  CONSIDER: cooldown, fairness, no instant action
END

TASK 5
BEGIN
  CONSIDER: same pattern, different labels, tested transitions
END
```

## 🔗 Resources

- [Official Python documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python tutorial: More Control Flow Tools](https://docs.python.org/3.14/tutorial/controlflow.html)
- [pygame-ce documentation: sprite](https://pyga.me/docs/ref/sprite.html)

## 🧭 Takeaways

- Enemy AI begins with named states, not complicated math.
- State decisions should be small and testable.
- Priority order matters when multiple signals are true.
- Rendering should use the decision, not own the decision.

