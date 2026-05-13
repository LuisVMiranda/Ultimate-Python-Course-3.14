# Month 02: State Machines and Text Adventures

## 🎯 Month Goal

By the end of this month, learners can build a small branching text adventure that uses explicit states, scene data, validated commands, inventory flags, clean rendering, and deterministic tests. The capstone is a terminal story game that feels creative while still being engineered like a maintainable program.

This month keeps graphics out of scope. The professional goal is to make game flow visible: which scene the player is in, which commands are accepted, what changes after each command, and why the game ends.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | State-machine mental model | Learner can model menu, playing, won, lost, and quit states. |
| 2 | Scenes, commands, and transitions | Learner can move between story locations without tangled `if` blocks. |
| 3 | Inventory, flags, and branching choices | Learner can track story facts without unsafe global variables. |
| 4 | Rendering, tests, and capstone assembly | Learner can test story paths and present a small text adventure. |

## Lessons

1. `01-state-machine-mental-models.md`
2. `02-scenes-commands-and-transitions.md`
3. `03-inventory-flags-and-branching-choices.md`
4. `04-rendering-story-feedback-and-player-context.md`
5. `05-testing-story-paths-and-invalid-commands.md`
6. `06-branching-story-game-capstone.md`

## Capstone

Build a branching story game where the player explores a few connected scenes, collects or uses simple items, unlocks at least one alternate path, and reaches a clear ending. The project should keep scene definitions as data, parse player commands safely, update immutable or well-contained state, render useful feedback, and include tests for valid paths, invalid commands, inventory gates, and ending conditions.

## Quality Gates

- Learner can explain a state machine as a controlled map of allowed situations and transitions.
- Learner can separate scene data from command parsing and state updates.
- Learner can validate terminal input without crashing or treating arbitrary text as code.
- Learner can track inventory and story flags in small data structures.
- Learner can test story paths without using interactive `input()`.
- Learner can describe the capstone honestly as a terminal story prototype with tested rules.
