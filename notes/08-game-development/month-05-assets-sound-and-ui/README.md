# Month 05: Assets, Sound, and UI

## 🎯 Month Goal

By the end of this month, learners can add local assets, sound-event planning, menus, HUD text, and polished feedback to a small `pygame-ce` project without losing the clean architecture built in earlier months.

This month treats art, audio, and interface polish as engineering responsibilities. A game can look friendly and still have strict file boundaries, testable state transitions, readable UI models, and a default path that runs without opening a window or requiring an audio device.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Asset folders, manifests, and safe loading | Learner can describe and validate a local asset contract. |
| 2 | Image assets, sprite sheets, and animation | Learner can model frames and animation timing cleanly. |
| 3 | Sound events, menu flow, and state transitions | Learner can separate audio intent and UI screens from gameplay rules. |
| 4 | HUD feedback, accessibility, and capstone polish | Learner can assemble a polished menu and HUD prototype. |

## Lessons

1. `01-local-asset-folders-and-safe-loading.md`
2. `02-image-assets-sprite-sheets-and-animation.md`
3. `03-sound-effects-music-and-audio-boundaries.md`
4. `04-menu-state-and-screen-flow.md`
5. `05-hud-feedback-and-accessible-text.md`
6. `06-polished-menu-and-hud-capstone.md`

## Capstone

Build a polished menu and HUD prototype for the arcade collector game. The capstone should include a title menu, play state, pause/win flow, score HUD, message text, visual feedback, and sound-event planning. It may use generated placeholder surfaces instead of external art files, but the structure must be ready for safe local assets later.

## Quality Gates

- Learner can explain why assets need a folder contract and validation before loading.
- Learner can use `pathlib.Path` to keep asset references local and readable.
- Learner can model animation frames and UI states without mixing them into one large loop.
- Learner can separate sound-event decisions from actual playback.
- Learner can render HUD text with readable contrast and stable placement.
- Learner can test menu transitions, scoring feedback, asset manifest validation, and HUD messages without opening an interactive window.
