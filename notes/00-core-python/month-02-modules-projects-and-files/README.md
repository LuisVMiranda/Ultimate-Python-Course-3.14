# Month 02: Modules, Projects, and Files

## 🎯 Month Goal

By the end of this month, learners should be able to turn beginner scripts into small organized Python projects. The month builds toward a safe **file organizer CLI** that previews file moves, uses modules, works inside a virtual environment, reads command-line arguments, handles filesystem errors, and includes basic tests for planning logic.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Project folders, virtual environments, and repeatable setup | Create a clean Python project workspace without mixing tools and code. |
| 2 | Modules, imports, packages, and script entry points | Split code across files and run project code intentionally. |
| 3 | Standard-library filesystem tools | Inspect, categorize, copy, and move files with safe path habits. |
| 4 | CLI arguments, tests, review, and capstone | Build and verify a dry-run-first file organizer. |

## 📚 Lessons

1. `01-project-folders-and-virtual-environments.md`
2. `02-modules-imports-and-entry-points.md`
3. `03-standard-library-file-tools.md`
4. `04-command-line-interfaces-with-argparse.md`
5. `05-testing-project-logic.md`
6. `06-file-organizer-capstone.md`

## 🧭 Prerequisites

Before starting this month, learners should be able to:

- Write small scripts with variables, functions, loops, dictionaries, and lists.
- Read and write text files without hard-coding private machine paths.
- Explain the difference between a value, a function, and a file on disk.
- Run a Python file from the terminal and recognize the current working directory.
- Read a simple traceback and locate the line that caused the failure.

> Study rule: do not treat project structure as decoration. A project folder is the boundary that tells future readers where code, tests, data, documentation, and generated output belong.

## 🗺️ Professional Progression

| Skill Layer | Learner Question | Professional Habit |
|---|---|---|
| Environment | "Which Python am I running?" | Prove interpreter and virtual environment provenance before debugging packages. |
| Module design | "Where should this code live?" | Keep importable logic free from command-line side effects. |
| Filesystem work | "What will this script touch?" | Preview plans, validate boundaries, and report relative paths when possible. |
| CLI behavior | "How does a user control it?" | Parse arguments separately from validation, planning, and file changes. |
| Tests | "How do I know it is safe?" | Test pure planning first, then sandbox side effects with temporary fixtures. |
| Capstone | "Can this become portfolio evidence?" | Ship a small tool with dry-run behavior, clear errors, and review notes. |

## 📆 Weekly Evidence Checklist

| Week | Evidence To Produce | Review Questions |
|---|---|---|
| 1 | A project folder with `README.md`, source package, tests folder, and ignored generated output. | Can another learner explain what belongs in each folder? Can the learner prove the active interpreter? |
| 2 | A small package that can be imported safely and executed intentionally. | Does importing the package avoid moving files, printing reports, or parsing CLI arguments? |
| 3 | A dry-run file plan that records source, destination, category, and reason without changing user files. | Are folders, symlinks, unsupported paths, private paths, and naming conflicts handled deliberately? |
| 4 | A tested CLI capstone with preview and explicit apply modes. | Do tests cover planning behavior, validation failures, destination naming, and user-facing exit codes? |

## 🧪 Assessment Rubric

| Level | What The Work Shows |
|---|---|
| Needs revision | The project works only from one machine path, mixes parsing with file changes, or requires manual cleanup after tests. |
| Meets expectations | The CLI previews changes, validates source and output folders, avoids overwrites, and has tests for the main planner behavior. |
| Strong | The design separates planner, reporter, CLI, and applier logic; tests use temporary fixtures; errors are clear and privacy-aware. |
| Portfolio-ready | The repository includes a short README, realistic sample output, a safety explanation, known limitations, and a reviewer can run the tests without touching personal files. |

## 🛡️ Safety And Reliability Standards

- Default to **preview first**. Moving files should require an explicit apply flag.
- Never teach learners to build shell commands for file movement in this month.
- Keep real personal folders, downloads folders, cloud-sync folders, and secret-containing directories out of practice runs.
- Validate that the output folder is not inside the scanned source folder unless the design has a tested reason.
- Treat `Path.exists()` and destination-name checks as planning evidence, not as perfect protection against races.
- Use Python 3.14 `pathlib` behavior deliberately: `Path.copy()` and `Path.move()` are useful, but the project must still choose an overwrite and conflict policy before calling them.
- Use Python 3.14 `argparse` features such as `suggest_on_error=True` and `color=False` where they improve beginner usability or plain-text test output.

## 🧼 Instructor Notes

- Ask learners to draw the capstone architecture before they code: `cli`, `planner`, `reporter`, `applier`, and `tests`.
- Require at least one failed-run journal entry. A strong learner should explain what failed, what evidence they collected, and which boundary they changed.
- Review import-time behavior early. If `import organizer` moves files, reads a real user directory, or prints reports, the design is not ready for the capstone.
- Prefer small, named functions over a long "main script." Month 02 is where beginner scripts start becoming maintainable programs.
- When reviewing tests, reward behavior coverage more than line coverage. A test that proves "no files move during preview" is more valuable than a shallow test that only imports a module.

## 💼 Portfolio Evidence

By the end of the month, learners should be able to show:

- A short project README explaining what the file organizer does and what it refuses to do.
- A sample dry-run report with fictional files.
- A small test suite that runs without needing real personal folders.
- A paragraph explaining the difference between preview mode and apply mode.
- A limitations section that mentions overwrite policy, symlink policy, unsupported file kinds, and race-condition limits.

## 🧪 Capstone

Build a **file organizer CLI** that can:

- Scan one source folder.
- Categorize files by extension.
- Preview the move plan before changing files.
- Move files into category folders only when the learner passes an explicit flag.
- Avoid overwriting existing files.
- Skip folders and unsupported paths.
- Print clear summaries.
- Test categorization, destination naming, and plan generation.

## 🧼 Quality Gates

- The learner can explain why projects need folders, modules, and virtual environments.
- The learner can run project code with `python file.py` and `python -m package.module`.
- The learner can use `pathlib.Path` for readable filesystem work.
- The learner can build a small `argparse` CLI with helpful errors.
- The learner can keep file-moving code dry-run-first and testable.
- The learner can avoid unsafe patterns such as blind overwrites, broad exception hiding, and shell-based file operations.

## 🔗 Core References

- [Python 3.14 Tutorial: Modules](https://docs.python.org/3.14/tutorial/modules.html)
- [Python 3.14 `venv` documentation](https://docs.python.org/3.14/library/venv.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
