# Month 11: Packaging Desktop Apps

## 🎯 Month Goal

By the end of this month, you will be able to turn a small Tkinter desktop utility into a project that can be installed, launched, smoke-tested, and handed to another developer with clear packaging expectations.

Packaging does not magically make weak code professional. It exposes weak project shape, hidden file paths, missing metadata, unsafe assumptions, and untested startup behavior. This month keeps the GUI optional behind `--show`, keeps automated checks headless, and teaches the habits that make a desktop app shippable.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Packaging mental models and project shape | Explain what must be separated before distribution. |
| 2 | `pyproject.toml` and GUI entry points | Describe package metadata, Python version support, and Windows GUI launch behavior. |
| 3 | Resources, app data, and release folders | Keep bundled files and user-created files in the right places. |
| 4 | Smoke checks and capstone packaging | Build a small installable utility project skeleton with deterministic checks. |

## Lessons

1. `01-packaging-mental-models-and-project-shape.md`
2. `02-pyproject-and-gui-entry-points.md`
3. `03-app-data-resources-and-safe-paths.md`
4. `04-build-smoke-checks-and-release-folders.md`
5. `05-testing-packaged-desktop-behavior.md`
6. `06-installable-utility-capstone.md`

## Capstone

Build a package-ready checklist utility. The capstone writes a realistic `src/` project skeleton, includes `pyproject.toml` with a GUI entry point, validates metadata with `tomllib`, creates package resources, runs headless smoke checks, and leaves GUI launch behind an explicit `--show` flag.

## Quality Gates

- Learner can explain the difference between project code, package metadata, release artifacts, bundled resources, and user data.
- Learner can read a basic `pyproject.toml` and identify `requires-python`, dependencies, scripts, and GUI scripts.
- Learner can keep Tkinter startup optional for tests and automation.
- Learner can stage release files without copying private user data.
- Learner can describe where third-party freezing tools fit and why standard packaging checks still matter first.
