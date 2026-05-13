# Month 12: Packaging Portfolio Capstone

## 🎯 Month Goal

By the end of this month, learners can assemble a small Python package portfolio that a reviewer can inspect without guessing: project layout, metadata, CLI behavior, documentation, tests, dependency evidence, artifact notes, reproducibility notes, and release-boundary language.

This month is a local-only capstone. Learners create fictional package evidence under `generated/`, validate it with Python's standard library, and write a portfolio review report. They do not install packages, build real artifacts, publish releases, contact package indexes, run shell commands from lesson code, read credentials, or use private indexes.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Portfolio evidence | Explain what a distributable package portfolio should prove. |
| 2 | Package shape and metadata | Review layout, `pyproject.toml`, public modules, and entry points. |
| 3 | Docs, tests, dependencies, and artifacts | Connect evidence to user-facing behavior and release risk. |
| 4 | Capstone report | Generate a local portfolio readiness report with tests and blockers. |

## Lessons

1. `01-packaging-portfolio-evidence.md`
2. `02-release-evidence-inventory.md`
3. `03-polished-package-layout-review.md`
4. `04-cli-docs-tests-and-metadata-review.md`
5. `05-release-boundaries-and-portfolio-story.md`
6. `06-polished-distributable-package-capstone.md`

## Capstone

Learners build a local package portfolio reviewer for a fictional command-line package. The tool creates a controlled package-shaped project, checks metadata, layout, docs, tests, CLI contract notes, dependency hygiene, artifact evidence, reproducibility notes, and release boundaries, then writes a JSON report under `generated/`.

## Quality Gates

- Learner can explain the difference between a usable package, a release candidate, and a published package.
- Learner can identify portfolio evidence across layout, metadata, docs, tests, CLI behavior, dependencies, artifacts, and reproducibility.
- Learner can keep generated capstone files local and fictional.
- Learner can record blockers, warnings, strengths, and remaining gates without overstating release readiness.
- Learner can test the reviewer with deterministic pass and fail cases.
- Learner can present a package portfolio honestly for a teammate, maintainer, or hiring reviewer.
