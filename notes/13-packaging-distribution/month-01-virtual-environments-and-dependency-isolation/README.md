# Month 01: Virtual Environments And Dependency Isolation

## 🎯 Month Goal

This month teaches learners how to keep each Python project isolated, reproducible, and reviewable. By the end, learners can create a project-specific virtual environment, install dependencies deliberately, record dependency intent, diagnose interpreter mismatches, and produce a safe setup plan for a small project.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Isolation mental models | Explain why global installs create project risk. |
| 2 | Creating and using `.venv` | Create an environment and run Python from it. |
| 3 | Installing and recording dependencies | Use `python -m pip` and maintain a requirements file. |
| 4 | Diagnostics and capstone | Build a local setup scaffold with checks and documentation. |

## Lessons

1. `01-why-project-isolation-matters.md`
2. `02-creating-and-using-venv.md`
3. `03-installing-packages-with-python-m-pip.md`
4. `04-recording-requirements-and-recreate-steps.md`
5. `05-diagnosing-environment-mismatches.md`
6. `06-isolated-project-setup-capstone.md`

## Capstone

Build a local isolated-project setup scaffold for a fictional text-reporting utility. The capstone creates a contained project folder under `generated/month01-packaging-setup/`, writes a safe `requirements.txt`, records setup commands without executing package installs, and includes deterministic `unittest` checks.

## Quality Gates

- Learner can explain the difference between a Python installation, a virtual environment, and a project folder.
- Learner can create and use `.venv` without committing it to source control.
- Learner can use `python -m pip` to target the intended interpreter.
- Learner can record dependency intent without leaking secrets or private paths.
- Learner can diagnose common environment mismatches with evidence.
- Learner can produce a setup note that another developer can recreate.
