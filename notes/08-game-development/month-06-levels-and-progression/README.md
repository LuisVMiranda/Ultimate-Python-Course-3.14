# Month 06: Levels and Progression

## 🎯 Month Goal

By the end of this month, learners can turn a one-screen `pygame-ce` prototype into a small multi-level game with level data, progression rules, win/loss feedback, checkpoints, and tests that protect the campaign flow.

This month keeps the game modest on purpose. The professional habit is not "make twenty levels quickly." The habit is to define what a level is, validate the data before trusting it, separate progression from rendering, and test the edge cases that would otherwise frustrate players.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Level structure and validated data | Learner can describe a level contract and reject bad level definitions. |
| 2 | Progression rules and transitions | Learner can unlock, enter, complete, and restart levels predictably. |
| 3 | Checkpoints, lives, and failure feedback | Learner can handle player failure without confusing state loss. |
| 4 | Multi-level capstone and tests | Learner can assemble a small campaign that runs tests by default. |

## Lessons

1. `01-level-structure-and-progression-mental-models.md`
2. `02-level-data-validation-and-loading.md`
3. `03-level-transitions-goals-and-unlocks.md`
4. `04-checkpoints-lives-and-failure-feedback.md`
5. `05-testing-multi-level-rules-and-edge-cases.md`
6. `06-multi-level-game-capstone.md`

## Capstone

Build a multi-level arcade collector prototype. The capstone should include several built-in levels, validated level data, locked exits until objectives are complete, score carried between levels, player restart behavior, and tests for blocked movement, coin collection, level advancement, and final victory.

## Quality Gates

- Learner can explain the difference between level data, player state, and campaign progression.
- Learner can validate local level text before using it in the game.
- Learner can keep progression rules testable outside the interactive loop.
- Learner can model failure, restart, checkpoint, and victory feedback clearly.
- Learner can avoid reparsing levels or reloading assets every frame.
- Learner can run the capstone's tests without opening a window.
