# Month 12: Game Portfolio Capstone

## 🎯 Month Goal

This month helps learners turn the previous game-development skills into one complete small game that is easy to explain, test, run, and show in a portfolio. By the end, learners can scope a tiny but finished game, separate game systems, tune player feedback, run smoke checks, package a local release folder, and write a clear project story.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Capstone scope and architecture | Define a small game loop, screens, data, and finish criteria. |
| 2 | Core mechanics and feedback | Build deterministic player, target, enemy, scoring, and state rules. |
| 3 | Quality, privacy, and performance | Add tests, smoke checks, save/report boundaries, and frame-budget thinking. |
| 4 | Portfolio handoff | Prepare a release checklist, README story, and final capstone review. |

## Lessons

1. `01-portfolio-game-scope-and-finish-criteria.md`
2. `02-capstone-architecture-and-game-systems.md`
3. `03-core-mechanics-scoring-and-win-loss-rules.md`
4. `04-polish-feedback-accessibility-and-player-options.md`
5. `05-tests-release-checks-and-portfolio-readme.md`
6. `06-complete-small-game-capstone.md`

## Capstone

Learners build **Star Orchard**, a tiny arcade game where the player collects stars, avoids a patrolling hazard, earns a score, and reaches a clear win or loss screen. The capstone includes deterministic rules, a privacy-aware local report, smoke checks, and a portfolio README outline. The playable version uses `pygame-ce`, while the test paths keep core rules runnable without opening a window.

## Quality Gates

- Learner can explain why a finished small game is better portfolio evidence than an unfinished large game.
- Learner can separate input, update, render, state, persistence/reporting, and release concerns.
- Learner can test scoring, win/loss, collision, and option rules deterministically.
- Learner can keep profile/report data local, minimal, and free of private absolute paths.
- Learner can describe frame-budget risks and avoid expensive per-frame work.
- Learner can write a project README that tells reviewers what was built, how to run it, and what engineering decisions matter.
