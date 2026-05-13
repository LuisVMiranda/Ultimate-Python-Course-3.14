# Month 11: Packaging And Distribution

## 🎯 Month Goal

This month teaches learners how to turn a working Python game prototype into a playable local release. By the end, learners can describe release folders, write basic packaging metadata, include local assets intentionally, create a zipapp build, run smoke checks, and prepare a release handoff without leaking private machine details.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Release mental models | Explain what changes when code becomes a player-facing build. |
| 2 | Project metadata and environments | Read `pyproject.toml`, separate source from build output, and recreate environments. |
| 3 | Assets and archives | Validate packaged assets and create a local `.pyz` release archive. |
| 4 | Smoke checks and handoff | Run quick release checks and write a privacy-aware release report. |

## Lessons

1. `01-release-build-mental-models.md`
2. `02-project-layout-pyproject-and-environments.md`
3. `03-packaging-assets-and-resource-paths.md`
4. `04-creating-local-zipapp-builds.md`
5. `05-release-smoke-tests-and-player-launch-checks.md`
6. `06-playable-release-build-capstone.md`

## Capstone

Learners build a standard-library release checklist for a small game. The capstone validates package metadata, checks declared assets, creates a `.pyz` build, runs smoke checks, and writes a local release report that records useful facts without exposing absolute private paths.

## Quality Gates

- Learner can explain the difference between source code, development environment, build artifact, and release folder.
- Learner can read packaging metadata without hard-coding assumptions.
- Learner can validate asset names and paths before including them in a build.
- Learner can create and inspect a local `zipapp` archive.
- Learner can run smoke checks that prove launch behavior without opening a full game window.
- Learner can write a release report that is useful, repeatable, and privacy-aware.
