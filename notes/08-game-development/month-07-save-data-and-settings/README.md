# Month 07: Save Data And Settings

## 🎯 Month Goal

This month teaches learners how games remember progress without becoming fragile. By the end, learners can design a small persistent profile, validate JSON save data, store settings safely, recover from corrupt files, and avoid writing to disk every frame.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Persistence mental models | Explain what should and should not be saved. |
| 2 | JSON profiles and validation | Convert game state into a checked data format. |
| 3 | Safe paths and writes | Store files inside an allowed local profile folder. |
| 4 | Settings, recovery, and tests | Build a persistent profile capstone with corrupt-file handling. |

## Lessons

1. `01-persistence-mental-models.md`
2. `02-json-save-data-and-schema-validation.md`
3. `03-safe-profile-paths-and-atomic-writes.md`
4. `04-settings-menu-flow-and-player-options.md`
5. `05-testing-save-load-and-corrupt-files.md`
6. `06-persistent-game-profile-capstone.md`

## Capstone

Learners build a terminal-tested persistent game profile module for an arcade-style game. The capstone saves progress, settings, and recent achievements to JSON, validates all loaded data, recovers from damaged files, and keeps gameplay logic separate from filesystem code.

## Quality Gates

- Learner can explain why save data is a boundary input.
- Learner can validate loaded JSON before trusting it.
- Learner can keep save paths inside a known profile directory.
- Learner can test missing, valid, and corrupt save files.
- Learner can avoid repeated per-frame disk writes.

