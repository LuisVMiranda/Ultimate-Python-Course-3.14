# Month 10: Testing GUI-Adjacent Logic

## 🎯 Month Goal

By the end of this month, you will be able to test the parts of a desktop application that matter most without needing every test to open a real window.

Desktop apps are often hard to test when all of the behavior is buried inside button callbacks. This month teaches a more professional habit: keep validation, models, commands, persistence choices, and view formatting in normal Python objects, then let Tkinter call those objects.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Separate widgets from decisions | Identify what belongs outside the GUI layer. |
| 2 | Test models, commands, and view helpers | Write focused `unittest` checks for desktop core behavior. |
| 3 | Use fixtures and fakes | Test file/storage/callback boundaries without touching private user data. |
| 4 | Capstone integration | Build a tested desktop core with an optional Tkinter shell. |

## Lessons

1. `01-separating-widgets-from-logic.md`
2. `02-models-commands-and-view-helpers.md`
3. `03-testing-validation-and-state-transitions.md`
4. `04-testing-file-and-storage-boundaries-with-fixtures.md`
5. `05-testing-callbacks-with-fakes-and-adapters.md`
6. `06-tested-desktop-core-capstone.md`

## Capstone

Build a tested desktop core for a small service-ticket triage tool. The core validates records, routes commands, formats rows for a view, saves data through an adapter, and reports user-facing status. The Tkinter interface is available only with `--show`; the default run and `--test` mode stay headless.

## Quality Gates

- Learner can explain why widget code should stay thin.
- Learner can test validation, commands, state transitions, and view helpers with `unittest`.
- Learner can use `tempfile`, `pathlib`, and fakes without exposing private local files.
- Learner can keep GUI callbacks responsive, deterministic, and low-risk.
- Learner can describe what still needs manual GUI testing after automated core tests pass.

