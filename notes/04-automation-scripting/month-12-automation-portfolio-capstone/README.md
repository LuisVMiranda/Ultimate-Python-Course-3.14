# Month 12: Automation Portfolio Capstone

## 🎯 Month Goal

By the end of this month, you will be able to turn several safe automation habits into one portfolio-ready toolkit that a teammate could run, review, test, and maintain. You will design a workflow toolkit with a clear command-line contract, dry-run planning, guarded apply mode, structured evidence, handoff documentation, and tests that prove the tool stays inside approved boundaries.

This month is the bridge from "I can write scripts" to "I can ship useful internal tools responsibly."

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Requirements and architecture | Define the toolkit's purpose, side effects, users, and safety rules. |
| 2 | CLI, configuration, and dry-run planning | Build a predictable command contract and reviewable work plan. |
| 3 | Evidence, handoff, and release packaging | Write JSON evidence, operator notes, and a portable handoff bundle. |
| 4 | Capstone integration | Assemble and test the team-ready workflow toolkit. |

## Lessons

1. `01-portfolio-toolkit-requirements-and-architecture.md`
2. `02-project-layout-configuration-and-cli-contracts.md`
3. `03-workflow-planning-safety-reviews-and-dry-runs.md`
4. `04-evidence-reports-handoff-docs-and-audit-trails.md`
5. `05-packaging-team-handoff-and-operating-instructions.md`
6. `06-team-ready-workflow-toolkit-capstone.md`

## Capstone

Build a team-ready workflow toolkit for generated-report cleanup. The toolkit will:

- accept a workspace, output folder, mode, and operator name;
- validate paths before scanning or writing;
- build a dry-run cleanup plan before applying changes;
- delete only generated files with approved suffixes;
- write structured JSON evidence for every run;
- write a short operator handoff note;
- create a reviewable ZIP handoff bundle;
- include tests for dry-run, apply, blocked paths, evidence, and packaging behavior.

## Quality Gates

- Learner can explain the toolkit's users, side effects, and safety boundaries.
- Learner can design a CLI contract that is predictable and documented.
- Learner can separate planning, applying, reporting, and packaging.
- Learner can prove dry-run behavior before destructive behavior.
- Learner can keep private paths and secrets out of shared evidence.
- Learner can prepare a portfolio README that explains tradeoffs honestly.
