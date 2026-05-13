# Month 03: Coordinates, Movement, and Collision

## 🎯 Month Goal

By the end of this month, learners can build a small grid puzzle game where a player moves through a map, respects walls, reaches goals, receives clear feedback, and verifies movement rules with deterministic tests.

This month stays in the terminal. The professional goal is to make spatial rules visible before adding graphics: where the player is, which moves are legal, what blocks movement, and how the game proves those rules.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Coordinates and grid mental models | Learner can represent row and column positions safely. |
| 2 | Movement commands and state updates | Learner can turn validated commands into predictable position changes. |
| 3 | Collision, walls, goals, and boundaries | Learner can block illegal moves without crashing or hiding rules. |
| 4 | Rendering, tests, and capstone assembly | Learner can display a grid puzzle and test blocked moves and winning paths. |

## Lessons

1. `01-coordinate-systems-and-grid-mental-models.md`
2. `02-movement-commands-and-player-state.md`
3. `03-walls-goals-and-collision-boundaries.md`
4. `04-rendering-grid-feedback-and-level-data.md`
5. `05-testing-grid-rules-and-blocked-moves.md`
6. `06-grid-puzzle-game-capstone.md`

## Capstone

Build a terminal grid puzzle game where the player moves with simple commands, cannot walk through walls, can push one crate onto a goal, and wins only when the crate reaches the target. The project should keep level data separate from movement logic, validate player commands, render useful feedback, and include tests for valid movement, blocked movement, crate pushing, invalid commands, and the winning condition.

## Quality Gates

- Learner can explain row and column coordinates without mixing them up.
- Learner can separate command parsing, movement rules, collision checks, rendering, and tests.
- Learner can reject moves outside the grid or into walls.
- Learner can write deterministic tests for movement and blocked moves without interactive input.
- Learner can avoid unnecessary redraw work in larger future grids.
- Learner can describe the capstone honestly as a terminal puzzle prototype with tested rules.
