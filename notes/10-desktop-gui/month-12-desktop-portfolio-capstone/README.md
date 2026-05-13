# Month 12: Desktop Portfolio Capstone

## 🎯 Month Goal

By the end of this month, you will be able to design, build, test, and present a polished local desktop application that shows job-ready Python desktop engineering habits.

This month is not about adding more widgets for their own sake. It is about proving that you can turn the skills from the previous months into a coherent product: clear scope, validated data, safe local storage, responsive workflow, accessibility-minded UI, privacy-aware file handling, deterministic tests, and a professional handoff.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Portfolio scope and architecture | Define a realistic local app and separate core, storage, and UI responsibilities. |
| 2 | Domain model, validation, and persistence | Build validated records and a SQLite repository that can be tested without a window. |
| 3 | Tkinter workflow and user polish | Connect the core to a usable GUI with status text, keyboard flow, and safe feedback. |
| 4 | Capstone review and handoff | Run tests, review privacy/accessibility/release readiness, and prepare portfolio evidence. |

## Lessons

1. `01-portfolio-scope-and-architecture.md`
2. `02-domain-model-validation-and-user-stories.md`
3. `03-local-persistence-and-safe-app-data.md`
4. `04-tkinter-workflow-polish-and-responsiveness.md`
5. `05-portfolio-review-tests-and-handoff.md`
6. `06-polished-local-application-capstone.md`

## Capstone

Build a polished local service-case tracker. The capstone keeps a fictional support queue in SQLite, validates user input, stores data only in an explicit local workspace path, exposes deterministic tests through `--test`, runs a safe demo by default, and opens the Tkinter interface only when the learner passes `--show`.

## Quality Gates

- Learner can explain the app's user, workflow, constraints, and portfolio value.
- Learner can separate domain logic, repository code, presentation helpers, and Tkinter wiring.
- Learner can validate records before saving them.
- Learner can use parameterized SQLite queries and deterministic local database tests.
- Learner can keep GUI launch explicit while proving behavior with headless tests.
- Learner can document privacy, accessibility, packaging, and manual review limits honestly.
