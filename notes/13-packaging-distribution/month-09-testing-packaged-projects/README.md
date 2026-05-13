# Month 09: Testing Packaged Projects

## 🎯 Month Goal

By the end of this month, learners can explain why packaged-project tests go beyond ordinary source-tree tests, design local checks for installed behavior, verify import-package and distribution-package naming, test CLI entry-point functions, and produce a package test-suite report before release.

This month stays local-only. Learners inspect fictional package metadata, source-layout notes, entry-point declarations, and deterministic test evidence without installing packages, querying package indexes, publishing artifacts, or handling credentials.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Packaged-project testing mental models | Explain why source-tree tests are not enough. |
| 2 | Installed versus source-tree behavior | Spot import-shadowing and layout risks before release. |
| 3 | Names, metadata, and entry points | Check distribution names, import names, and CLI callable behavior. |
| 4 | Package test-suite report | Build a deterministic local report for package readiness. |

## Lessons

1. `01-packaged-project-testing-mental-models.md`
2. `02-source-tree-vs-installed-package-tests.md`
3. `03-import-package-and-distribution-name-checks.md`
4. `04-entry-point-and-cli-behavior-tests.md`
5. `05-metadata-and-package-layout-checks.md`
6. `06-package-test-suite-capstone.md`

## Capstone

Learners build a package test-suite reporter for a fictional project. The reporter creates controlled local package evidence, checks source-layout risk, distribution/import naming, entry-point declarations, CLI behavior, metadata fields, package file coverage, and test evidence, then writes a deterministic JSON report under `generated/`.

## Quality Gates

- Learner can distinguish source-tree tests from installed-package tests.
- Learner can explain why `src/` layout helps reveal packaging mistakes.
- Learner can distinguish distribution package names from import package names.
- Learner can test CLI entry-point functions without shell execution.
- Learner can produce deterministic local package test evidence without package-index calls or credentials.
- Learner can explain which release gates still remain after the package test suite passes.

