# Month 04: 2D Library Foundations

## 🎯 Month Goal

By the end of this month, learners can build a small 2D arcade collector prototype with a real game window, event handling, rectangle-based movement, sprite-like objects, collisions, scoring, frame timing, and deterministic tests for the rules that do not need a graphical display.

This month introduces `pygame-ce` as a practical 2D library while keeping the engineering habits from earlier terminal games: input stays at the boundary, update rules stay testable, rendering is separated from game state, and interactive play is optional during automated verification.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Windows, surfaces, coordinates, and drawing | Learner can open a window, draw simple shapes, and explain pixel coordinates. |
| 2 | Events, keyboard input, and player movement | Learner can translate user input into bounded movement. |
| 3 | Sprite-like objects, groups, and collisions | Learner can organize entities and detect overlaps clearly. |
| 4 | Timing, scoring, tests, and capstone assembly | Learner can build and verify a playable arcade collector prototype. |

## Lessons

1. `01-window-surfaces-and-graphical-game-loops.md`
2. `02-rectangles-drawing-and-screen-coordinates.md`
3. `03-events-keyboard-input-and-player-movement.md`
4. `04-sprite-like-objects-groups-and-collisions.md`
5. `05-frame-timing-scoring-and-testable-rules.md`
6. `06-arcade-collector-prototype-capstone.md`

## Capstone

Build a small arcade collector prototype where the player moves inside a window, collects coins, avoids walls, earns score, and wins when all collectibles are gathered. The project should use `pygame-ce` for the interactive layer, but the core rules should remain testable without opening a real window.

## Quality Gates

- Learner can explain the difference between event handling, updating, rendering, and timing.
- Learner can use `pygame.Rect` for position, size, movement, boundaries, and collision checks.
- Learner can validate controls and keep keyboard state out of pure rule functions.
- Learner can separate display code from deterministic game-state logic.
- Learner can test scoring, collection, blocked movement, and win conditions without interactive input.
- Learner can describe `pygame-ce` as a practical local library choice, not a magic engine that replaces architecture.
