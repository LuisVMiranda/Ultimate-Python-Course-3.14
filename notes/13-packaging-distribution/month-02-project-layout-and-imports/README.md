# Month 02: Project Layout And Imports

## 🎯 Month Goal

This month teaches learners how to arrange Python code so it can grow from a script into a package-shaped project. By the end, learners can explain modules, packages, `__init__.py`, import paths, `src/` layout tradeoffs, public API boundaries, and basic tests for package-shaped code.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Project layout mental models | Recognize which files belong at the project root, in `src/`, and in `tests/`. |
| 2 | Modules and packages | Use `__init__.py` and clear imports without surprising side effects. |
| 3 | Import paths and public APIs | Explain `src/` layout, import boundaries, and exported names. |
| 4 | Tests and capstone | Build and test a small package-shaped text utility. |

## Lessons

1. `01-project-layout-mental-models.md`
2. `02-modules-packages-and-init-files.md`
3. `03-src-layout-and-import-paths.md`
4. `04-public-api-and-private-internals.md`
5. `05-testing-package-shaped-code.md`
6. `06-package-shaped-utility-capstone.md`

## Capstone

Build a local package-shaped utility scaffold under `generated/month02-package-layout/`. The capstone creates a `src/text_cleaner/` package, a `tests/` folder, a short README, and a JSON layout report, then validates the public API and package behavior with deterministic `unittest` checks.

## Quality Gates

- Learner can distinguish a project folder, module, package, import package, and future distribution package.
- Learner can explain why `src/` layout makes accidental imports harder.
- Learner can keep import-time code quiet and predictable.
- Learner can expose a small public API while keeping helper functions internal.
- Learner can test package-shaped code without relying on live installs or private local paths.
