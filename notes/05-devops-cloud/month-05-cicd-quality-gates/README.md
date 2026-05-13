# Month 05: CI/CD Quality Gates

## 🎯 Month Goal

By the end of this month, you will be able to explain how continuous integration protects a Python project, design useful quality gates, write a small automated pipeline contract, and test pipeline configuration before a team depends on it.

Months 01 through 04 taught runtime context, configuration, filesystem safety, containers, and local service contracts. Month 05 turns those habits into repeatable checks that run every time code changes.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | CI/CD mental models | Explain pipelines, stages, jobs, runners, and quality gates. |
| 2 | Python test gates | Build a reliable local test command and machine-readable test summary. |
| 3 | Workflow configuration | Generate and review a conservative GitHub Actions workflow. |
| 4 | Pipeline capstone | Build a tested automated pipeline project with docs and guardrails. |

## Lessons

1. `01-cicd-mental-models-and-quality-gates.md`
2. `02-test-commands-exit-codes-and-fast-feedback.md`
3. `03-workflow-files-secrets-permissions-and-artifacts.md`
4. `04-matrix-builds-caches-and-reproducibility.md`
5. `05-failure-triage-flaky-tests-and-release-readiness.md`
6. `06-automated-test-pipeline-capstone.md`

## Capstone

Build an automated test pipeline kit for a small Python service. The project will:

- define quality gates that block unsafe changes;
- run deterministic Python tests with clear exit codes;
- generate a conservative workflow file;
- keep secrets out of logs and artifacts;
- review workflow permissions, branches, and artifact names;
- explain cache and matrix tradeoffs;
- produce a pipeline summary that a teammate can read after a failure.

## Quality Gates

- Learner can explain the difference between continuous integration and deployment.
- Learner can design gates around tests, linting, dependency checks, security review, and release evidence.
- Learner can treat workflow YAML as production code that needs review.
- Learner can avoid secret leaks, over-broad permissions, and unbounded artifacts.
- Learner can keep feedback fast while preserving enough evidence for debugging.
- Learner can triage a failed run without guessing from the final red status alone.
