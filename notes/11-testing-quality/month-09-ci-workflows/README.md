# Month 09: CI Workflows

## 🎯 Month Goal

By the end of this month, you will be able to design a beginner-friendly continuous integration workflow that runs Python quality checks automatically before a change is merged.

Month 08 taught you to build local quality gates. Month 09 moves those gates into a shared runner so every teammate sees the same checks, failures, logs, and pass/fail signal.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | CI mental models and workflow anatomy | Explain how events, jobs, steps, and runners fit together. |
| 2 | Python checks in CI | Run install, formatting, linting, and tests in a clear order. |
| 3 | Matrices, caches, artifacts, and logs | Compare environments without leaking private data or hiding failures. |
| 4 | Capstone | Build an automated check pipeline plan for a fictional Python package. |

## Lessons

1. `01-continuous-integration-as-team-safety-net.md`
2. `02-reading-workflow-yaml-and-job-structure.md`
3. `03-running-python-checks-in-ci.md`
4. `04-matrix-builds-and-cross-platform-feedback.md`
5. `05-secrets-permissions-caches-and-artifacts.md`
6. `06-automated-check-pipeline-capstone.md`

## Capstone

Build a local CI pipeline planner that models a GitHub Actions workflow for a fictional support-tools package. The capstone validates trigger choices, permission scope, Python version matrix entries, check order, artifact paths, and privacy-safe report output without calling GitHub, touching secrets, or running a live remote workflow.

## Quality Gates

- Learner can explain continuous integration in plain language.
- Learner can read the main parts of a workflow file.
- Learner can order Python CI checks from cheap feedback to behavior tests.
- Learner can explain when a matrix is useful and when it is noisy.
- Learner can keep logs, secrets, permissions, caches, and artifacts safe.
- Learner can design a CI pipeline that is repeatable, least-privilege, and useful in review.
