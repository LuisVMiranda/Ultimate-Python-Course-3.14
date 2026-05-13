# Month 08: Dependency Hygiene

## 🎯 Month Goal

By the end of this month, learners can review a Python package's dependency declarations, explain why each dependency exists, separate runtime needs from optional and development needs, and produce a local dependency hygiene report before release.

This month stays local-only. Learners inspect fictional `pyproject.toml` files, README notes, lock-file notes, and dependency-review evidence without installing packages, querying package indexes, publishing artifacts, or handling credentials.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Dependency hygiene mental models | Explain dependencies as external promises and risks. |
| 2 | Runtime dependencies and bounds | Review `dependencies`, `requires-python`, and version constraints. |
| 3 | Extras and development groups | Separate optional user features from internal tooling needs. |
| 4 | Repeatability and review reports | Produce a deterministic dependency review report before release. |

## Lessons

1. `01-dependency-hygiene-mental-models.md`
2. `02-project-dependencies-and-version-bounds.md`
3. `03-optional-dependencies-and-extras.md`
4. `04-dependency-groups-and-development-tools.md`
5. `05-lock-files-and-repeatable-environments.md`
6. `06-dependency-review-report-capstone.md`

## Capstone

Learners build a dependency review reporter for a fictional package. The reporter creates controlled local package metadata, checks runtime dependencies, optional extras, development dependency groups, version-bound notes, private markers, and lock-file evidence, then writes a deterministic JSON report under `generated/`.

## Quality Gates

- Learner can explain why every dependency should have a job.
- Learner can distinguish runtime dependencies, optional extras, development dependency groups, constraints, and lock-file evidence.
- Learner can spot missing Python version requirements, loose or suspicious dependency declarations, duplicate group names, private markers, and undocumented dependency purpose.
- Learner can keep dependency review local-only, deterministic, and free of secrets or package-index calls.
- Learner can explain which release gates still remain after a dependency review passes.

