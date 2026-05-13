# Month 04: CLI Entry Points

## 🎯 Month Goal

By the end of this month, learners can design a small command-line tool with an import-safe `main()` function, parse arguments with `argparse`, describe the tool in `[project.scripts]`, and test the CLI behavior before any real installation or publishing step.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | CLI and entry-point mental models | Explain the difference between running a module and installing a command. |
| 2 | Callable `main()` design | Keep CLI wiring separate from business logic. |
| 3 | Argument parsing and metadata | Build clear `argparse` interfaces and map them to `[project.scripts]`. |
| 4 | Tests and capstone | Verify command behavior and review an installable CLI scaffold. |

## Lessons

1. `01-cli-entry-point-mental-models.md`
2. `02-designing-callable-main-functions.md`
3. `03-argparse-for-installable-tools.md`
4. `04-project-scripts-in-pyproject.md`
5. `05-testing-cli-entry-points.md`
6. `06-installable-cli-capstone.md`

## Capstone

Learners create and review a fictional local package scaffold for an installable support-ticket reporting CLI. The capstone validates `pyproject.toml`, package layout, command names, callable object references, argument behavior, and local-only safety rules without building, installing, uploading, or using publishing credentials.

## Quality Gates

- Learner can explain how `[project.scripts]` creates installed console commands.
- Learner can write a callable CLI entry point that returns process-style exit codes.
- Learner can separate parsing, validation, core work, and printing.
- Learner can test CLI behavior without relying on the user's shell or machine paths.
- Learner keeps CLI examples local-only, deterministic, and free of secrets or publishing credentials.

