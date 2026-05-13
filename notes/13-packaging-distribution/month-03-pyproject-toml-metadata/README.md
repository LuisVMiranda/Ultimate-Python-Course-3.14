# Month 03: pyproject.toml Metadata

## 🎯 Month Goal

By the end of this month, learners can explain, read, validate, and draft a build-ready `pyproject.toml` for a small Python package without confusing project metadata, import-package layout, build-backend configuration, and publishing credentials.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Packaging metadata mental model | Explain what `pyproject.toml` is responsible for. |
| 2 | Build system and project tables | Draft minimal `[build-system]` and `[project]` sections. |
| 3 | Source layout and metadata safety | Connect metadata to package layout, README, license, and dependencies. |
| 4 | Build-ready review workflow | Validate a local package checklist before any build or publish step. |

## Lessons

1. `01-what-pyproject-toml-controls.md`
2. `02-build-system-table-and-backends.md`
3. `03-project-metadata-required-fields.md`
4. `04-source-discovery-and-package-names.md`
5. `05-readme-license-dependencies-and-classifiers.md`
6. `06-build-ready-package-capstone.md`

## Capstone

Learners create a local review tool that checks a fictional package scaffold for a readable `pyproject.toml`, a safe source layout, required metadata fields, README and license references, Python-version intent, and private-information leaks before the project moves toward real build artifacts in later months.

## Quality Gates

- Learner can explain `[build-system]`, `[project]`, and `[tool]` without mixing their responsibilities.
- Learner can distinguish a distribution package name from an import package name.
- Learner can parse TOML safely with Python 3.14's `tomllib`.
- Learner can spot missing or unsafe metadata before publishing.
- Learner keeps credentials, private indexes, private paths, and real user data out of package metadata.

