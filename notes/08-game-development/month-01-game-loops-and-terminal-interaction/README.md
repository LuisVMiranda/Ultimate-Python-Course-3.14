# Month 01: Game Loops and Terminal Interaction

## 🎯 Month Goal

By the end of this month, learners can build small terminal games that separate input, game-state updates, rendering, randomness, timing, and tests. The capstone is a number game suite that feels simple to play but is structured like a real software project.

This month keeps the interface intentionally lightweight. A terminal game lets learners focus on the engineering habits behind every game: clear state, predictable rules, safe input handling, deterministic tests, and loops that stop cleanly.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Game loop mental model | Learner can explain input, update, render, and exit checks. |
| 2 | Terminal input and commands | Learner can validate player input without crashing the game. |
| 3 | Randomness and repeatable tests | Learner can use seeded randomness for tests and unseeded randomness for play. |
| 4 | State, scoring, timing, and polish | Learner can assemble a small tested number game suite. |

## Lessons

1. `01-game-loop-mental-models.md`
2. `02-terminal-input-validation-and-commands.md`
3. `03-randomness-seeds-and-testable-rules.md`
4. `04-game-state-scoring-and-feedback.md`
5. `05-timing-replay-and-terminal-boundaries.md`
6. `06-number-game-suite-capstone.md`

## Capstone

Build a number game suite with at least two modes: a standard guessing game and a limited-attempt challenge. The project should validate input, keep state in small data structures, use `random.Random` in an injectable way, render friendly terminal feedback, include deterministic tests for rules, and avoid storing player data unless a later save-file lesson explicitly introduces that boundary.

## Quality Gates

- Learner can describe the game loop as input, update, render, and exit.
- Learner can keep terminal I/O outside the core rule functions.
- Learner can validate commands and numeric guesses without crashing.
- Learner can use seeded randomness in tests without making normal play predictable.
- Learner can write deterministic tests for win, lose, invalid input, and scoring paths.
- Learner can explain why this terminal project is a foundation for later 2D games.
