# Month 03: Command-Line Interfaces and Arguments

## 🎯 Month Goal

By the end of this month, learners should be able to design, build, test, and document small command-line tools that accept arguments safely and behave predictably.

The month builds toward a **reusable CLI tool**. It continues the Automation and Scripting safety pattern: preview before changing files, validate user-provided paths, return meaningful exit codes, and keep parsing separate from business logic.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | CLI mental models and argument vocabulary | Explain commands, options, flags, positional arguments, and exit codes. |
| 2 | `argparse` parsers and validation | Build helpful command interfaces with typed arguments and clear errors. |
| 3 | Reusable command structure | Separate parser construction, command handling, core logic, and output rendering. |
| 4 | Testing, documentation, and capstone | Test CLI behavior and ship a small reusable automation tool. |

## 📚 Lessons

1. `01-cli-mental-models-commands-flags-and-exit-codes.md`
2. `02-argparse-foundations-and-helpful-usage.md`
3. `03-validating-arguments-paths-and-modes.md`
4. `04-subcommands-and-reusable-cli-structure.md`
5. `05-testing-documenting-and-reviewing-cli-tools.md`
6. `06-reusable-cli-tool-capstone.md`

## 🧪 Capstone

Build a **reusable CLI tool** named `reportpack` that can:

- Preview a folder of text files.
- Validate that the input folder exists and is inside an allowed workspace.
- Count files, lines, words, and TODO markers.
- Write a Markdown report only when `--write` is provided.
- Keep a dry-run preview mode as the default behavior.
- Return clear exit codes for success, validation errors, and unexpected failures.
- Include tests for parser behavior, path validation, report generation, and write mode.

## 🧼 Quality Gates

- The learner can explain why CLIs need explicit arguments instead of hidden configuration.
- The learner can use `argparse` to define positional arguments, options, flags, defaults, and choices.
- The learner can keep `parse_args()` separate from the program's core work.
- The learner can validate path arguments before reading or writing files.
- The learner can avoid destructive defaults and require explicit write mode.
- The learner can test CLI behavior without relying on a real terminal session.

## 🔗 Core References

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `argparse` tutorial](https://docs.python.org/3.14/howto/argparse.html)
- [Python 3.14 `sys` documentation](https://docs.python.org/3.14/library/sys.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
