# Month 08: Enemy Logic And Simple AI

## 🎯 Month Goal

This month teaches learners how to make enemies feel intentional without making the game fragile. By the end, learners can model enemy states, write deterministic movement rules, test collision outcomes, tune difficulty pacing, and build a small chase-and-avoid game.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Enemy mental models | Describe patrol, chase, flee, and cooldown behavior. |
| 2 | Movement decisions | Build small, testable enemy decision functions. |
| 3 | Collisions and pacing | Handle damage, spawning, and difficulty without unfair surprises. |
| 4 | Integration and capstone | Combine tested rules with a `pygame-ce` chase-and-avoid prototype. |

## Lessons

1. `01-enemy-state-mental-models.md`
2. `02-patrol-chase-and-flee-decisions.md`
3. `03-collisions-damage-and-player-feedback.md`
4. `04-spawning-difficulty-and-pacing.md`
5. `05-testing-enemy-decisions-and-edge-cases.md`
6. `06-chase-and-avoid-game-capstone.md`

## Capstone

Learners build a small chase-and-avoid game prototype where enemies patrol, chase the player when close, avoid unsafe movement, collide predictably, and use deterministic tests for the rules that matter most.

## Quality Gates

- Learner can explain enemy state as a small decision model.
- Learner can keep AI decisions separate from rendering.
- Learner can test chase, flee, collision, and spawn rules.
- Learner can avoid expensive per-frame logic for simple enemies.
- Learner can validate local level/profile boundaries before trusting future content files.

