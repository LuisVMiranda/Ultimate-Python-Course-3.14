# 04 - Command-Line Interfaces with argparse

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a command-line interface is.
- Use `argparse` to parse positional arguments, options, and flags.
- Build a dry-run-first CLI for the file organizer.
- Use Python 3.14 `argparse` improvements intentionally.
- Keep command-line parsing separate from business logic.

## 🧠 Layman Explanation

A command-line interface, or CLI, is a form a user fills out by typing commands. Instead of clicking buttons, the user gives words and options:

```powershell
python -m organizer.cli sample_files --output organized --apply
```

The program reads those words and decides what to do.

> Mental model: a CLI turns typed instructions into structured values your program can trust more easily.

## 🌍 Why This Matters

Many professional Python tools are CLIs: data importers, test runners, deployment helpers, file utilities, security scanners, and report generators. A good CLI is predictable, scriptable, and friendly when the user makes a mistake.

For file automation, a CLI is also a safety boundary. The program can default to preview mode and require a clear `--apply` flag before changing files.

## 📚 CLI Vocabulary

| Term | Meaning | Example |
|---|---|---|
| Positional argument | Required value based on position | `sample_files` |
| Option | Named value | `--output organized` |
| Flag | On/off option | `--apply` |
| Parser | Object that defines accepted inputs | `argparse.ArgumentParser(...)` |
| Namespace | Parsed result object | `args.source` |
| Exit code | Number that tells the shell whether the command worked | `0` for success, nonzero for failure |
| Standard error | Output stream for errors and warnings | Help for invalid input |

## 🧭 CLI Design Before Code

Before adding options, decide what job the command performs. A professional CLI should make one reliable workflow obvious before it grows extra features.

For the file organizer, the workflow is:

1. Read a source folder.
2. Build a move plan.
3. Print the plan.
4. Stop safely unless the user passes `--apply`.
5. Apply the plan only after validation succeeds.

| Design Choice | Safer Default | Risky Alternative |
|---|---|---|
| File changes | Preview first | Move files immediately |
| Output path | Explicit `--output` | Guess based on current folder |
| Missing source | Clear parser or validation error | Crash with a traceback |
| Hidden files | Exclude until supported intentionally | Move files the user did not expect |
| Logs | Short summaries | Full private paths in shareable output |

> Professional rule: parse command text first, validate real-world facts second, and perform side effects last.

## 💻 A Small Parser

```python
import argparse
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="file-organizer",
        description="Preview or apply a simple file organization plan.",
        suggest_on_error=True,
    )
    parser.add_argument("source", type=Path, help="Folder containing files to organize.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("organized"),
        help="Folder where organized files should be placed.",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Actually move files. Without this flag, only preview the plan.",
    )
    return parser
```

Python 3.14 added `suggest_on_error` and color support to `argparse`. `suggest_on_error=True` helps when a user mistypes a choice or subcommand. Color is enabled by default when the terminal supports it, but you can turn it off with `color=False` when plain output is better for logs, tests, or teaching screenshots.

Python 3.14 also improved the default `prog` value so help text better reflects how `__main__` was actually executed. In this lesson, `prog="file-organizer"` is still useful because the capstone command has a friendly teaching name.

## 🧪 What `argparse` Checks And What It Does Not

`argparse` checks the shape of the command. It can answer questions like:

- Did the user provide the required source argument?
- Did the user choose one of the allowed values?
- Did a flag appear?
- Can this string be converted into a `Path`, `int`, or other type?

It does **not** prove that a path is safe to write into. That is business validation, and it belongs after parsing.

| Check | Belongs In Parser? | Belongs After Parsing? |
|---|---:|---:|
| `source` argument exists | Yes | No |
| `--summary-format` is `text` or `json` | Yes | No |
| Source folder exists | No | Yes |
| Source is not the same as output | No | Yes |
| Output is inside an allowed workspace | No | Yes |
| User passed `--apply` before moving files | Parser records it | Planner/enforcer checks it |

## 🧭 Parsing Without Doing Work

Keep parsing separate from file moving:

```python
def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = build_parser()
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    print(f"Source: {args.source}")
    print(f"Output: {args.output}")
    print(f"Apply changes: {args.apply}")
```

Passing `argv` is useful for tests because tests can call `parse_args(["sample_files", "--apply"])` without depending on the real terminal.

The `main()` function above prints values only so you can see the parsing result. A finished CLI should pass the values into validation and planner functions instead of mixing all work into `main()`.

## 💻 Validation After Parsing

Here is a small validation layer. It turns parsed values into a clear decision without moving files:

```python
import argparse
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class OrganizerCommand:
    source: Path
    output: Path
    apply_changes: bool
    summary_format: str


def validate_command(args: argparse.Namespace) -> OrganizerCommand:
    source = args.source.resolve()
    output = args.output.resolve()

    if not source.exists():
        raise ValueError(f"Source folder does not exist: {source}")
    if not source.is_dir():
        raise ValueError(f"Source must be a folder: {source}")
    if source == output:
        raise ValueError("Source and output folders must be different.")
    if output.is_relative_to(source):
        raise ValueError("Output folder must not be inside the source folder.")

    return OrganizerCommand(
        source=source,
        output=output,
        apply_changes=args.apply,
        summary_format=args.summary_format,
    )
```

This example uses `Path.resolve()` so later checks compare absolute paths, not spelling variations. It also blocks output folders inside the source folder because a file organizer could accidentally organize its own results on a later run.

⚠️ Validation should protect the workflow, not punish the user. Clear error messages help the user fix the command without reading source code.

## 💻 A More Complete Parser

Now add options that match the capstone:

```python
import argparse
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="file-organizer",
        description="Preview or apply a dry-run-first file organization plan.",
        epilog="Default behavior is preview only. Pass --apply to move files.",
        suggest_on_error=True,
        color=False,
    )
    parser.add_argument("source", type=Path, help="Folder containing files to organize.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("organized"),
        help="Folder where organized files should be placed.",
    )
    parser.add_argument(
        "--summary-format",
        choices=["text", "json"],
        default="text",
        help="Choose the summary format.",
    )
    parser.add_argument(
        "--include-hidden",
        action="store_true",
        help="Include hidden files when the planner supports them.",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Actually move files. Without this flag, only preview the plan.",
    )
    return parser
```

Notice `color=False`. This is not required in every project. It is useful here because beginners, tests, and copied lesson output are easier to compare when help text does not include terminal color codes.

## 🧯 Exit Codes And User-Facing Errors

A CLI communicates with both humans and other programs. Humans read messages. Other programs read exit codes.

| Result | Message Style | Exit Code |
|---|---|---:|
| Plan preview printed | Short normal output | `0` |
| Files moved successfully | Short normal output | `0` |
| User gave invalid arguments | Parser usage error | `2` |
| Parsed arguments fail validation | Clear validation error | `1` |
| Unexpected bug | Short failure message, traceback in debug mode only | `1` or higher |

`argparse` normally exits with a parser-managed error when command syntax is invalid. For project-specific validation, return your own code from a testable function:

```python
import argparse
import sys


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        command = validate_command(args)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    mode = "APPLY" if command.apply_changes else "PREVIEW"
    print(f"{mode}: organize {command.source.name} into {command.output.name}")
    return 0


def main() -> None:
    raise SystemExit(run())
```

Returning an integer from `run()` makes behavior easy to test. Raising `SystemExit` only at the edge keeps normal Python functions reusable.

## ⚠️ CLI Safety Rules

| Rule | Why |
|---|---|
| Default to dry-run mode | Prevents accidental file changes |
| Use clear flag names | `--apply` is more explicit than `--yes` |
| Validate paths after parsing | Parsing confirms shape, not real-world safety |
| Print what will change | Users need a chance to catch mistakes |
| Avoid shell strings | Shell commands increase injection and quoting risks |

The file organizer should not call shell commands like `move`, `mv`, `copy`, or `cp`. Use Python path and file APIs.

## 🔐 Privacy And Security Boundaries

CLI tools often print paths, filenames, usernames, folder names, and error messages. Those details may reveal private information if a learner copies output into a ticket, forum post, resume, or chat.

For beginner projects, prefer:

- Printing folder names or counts instead of full home-directory paths.
- Showing a preview table before any file-changing action.
- Refusing ambiguous commands instead of guessing.
- Avoiding shell command construction entirely.
- Keeping secrets, tokens, and private customer files out of examples.

| Unsafe Habit | Safer Habit |
|---|---|
| `print(source.resolve())` in shareable logs | Print `source.name` or a sanitized label |
| `subprocess.run(f"mv {source} {target}")` | Use `Path.rename()` or `shutil.move()` with validation |
| Accepting any output folder silently | Check source/output relationship |
| Hiding all exceptions | Catch expected validation errors and let real bugs be fixed |

## 💻 Choices Example

Sometimes a CLI should accept only known values:

```python
parser.add_argument(
    "--mode",
    choices=["preview", "apply"],
    default="preview",
    help="Choose whether to preview or apply the move plan.",
)
```

With Python 3.14, `suggest_on_error=True` can suggest a close valid choice when the user mistypes one.

Choices are strongest when the allowed values are truly fixed. Do not use `choices` for values that should come from the filesystem, user projects, or configuration files.

## 🧠 Debugging Investigation: Why Did The CLI Reject My Command?

When a CLI fails, debug in layers:

| Layer | Question | Example Investigation |
|---|---|---|
| Shell | Did the shell split the command as expected? | Add quotes around paths with spaces |
| Parser | Did `argparse` accept the shape? | Run with `--help` and compare names |
| Conversion | Did `type=Path` create the expected path object? | Print `repr(args.source)` during practice |
| Validation | Does the folder exist and pass safety checks? | Check `source.exists()` and `source.is_dir()` |
| Planner | Did the plan include the expected files? | Test planner with a small fixture folder |

Do not start by changing planner logic. First prove whether the command reached the planner at all.

## 🧪 Mini Lab: Test The CLI Boundary

Create a tiny test file later when Month 02 reaches testing:

```python
from pathlib import Path


def test_parser_records_preview_mode() -> None:
    args = build_parser().parse_args(["sample_files"])

    assert args.source == Path("sample_files")
    assert args.apply is False
    assert args.summary_format == "text"


def test_parser_records_apply_mode() -> None:
    args = build_parser().parse_args(["sample_files", "--apply", "--summary-format", "json"])

    assert args.apply is True
    assert args.summary_format == "json"
```

These tests do not move files. They only verify that the command boundary turns text into values correctly.

## 💡 Reminder

A CLI should make the safe path easy and the risky path explicit.

## 🧼 Clean-Code Lens

- Put parser creation in `build_parser()`.
- Put runtime orchestration in `main()`.
- Put reusable command behavior in `run(argv)`.
- Put project-specific safety checks in validation functions.
- Keep file planning in a separate module.
- Use `Path` as the parsed type for filesystem arguments.
- Choose flag names that describe consequences.
- Make testable functions accept `argv`.
- Return exit codes from the command boundary.
- Keep shareable output free of secrets and unnecessary private paths.

## ⚠️ Common Mistakes

- Making `--apply` the default and forcing users to opt into safety.
- Parsing arguments at import time, which makes tests and reuse harder.
- Assuming `type=Path` proves that the path exists or is safe.
- Returning success when the command rejected user input.
- Printing large private paths or file lists in logs meant for sharing.
- Building shell command strings from CLI values.
- Adding many options before the core command has one reliable workflow.
- Treating `type=Path` as a permission or safety check.
- Catching every exception and returning success anyway.
- Using `allow_abbrev` defaults without thinking about ambiguous long options in larger tools.

## 🎓 Degree-Level Extension

For deeper study, compare two CLI designs for the same file organizer:

| Design | Strength | Weakness |
|---|---|---|
| One command with flags | Simple for beginners and easy to document | Can become crowded as features grow |
| Subcommands such as `plan`, `apply`, `report` | Clear workflow boundaries | More parser structure to learn |

Professional teams choose based on user behavior, not aesthetics. If users run one workflow with a few switches, flags are fine. If users perform distinct jobs with different inputs, subcommands may be clearer.

Also consider the testing boundary:

- Parser tests verify text-to-value behavior.
- Validation tests verify safety rules.
- Planner tests verify move decisions.
- Integration tests verify the command returns the right exit code.
- Manual tests verify help text is understandable.

This separation prevents one large command function from becoming the hardest part of the project to test.

## 🗣️ Seminar Prompts

1. Should the file organizer allow the output folder to be inside the source folder if the learner passes `--apply` twice? Defend your answer.
2. When is it acceptable for a CLI to print full absolute paths?
3. Is `--yes` a good name for a destructive action flag, or is `--apply` clearer?
4. Should parser errors, validation errors, and planner errors use the same exit code?
5. What information belongs in `--help`, and what belongs in the project `README.md`?

## 📋 Review Rubric

Use this rubric before calling your CLI professional:

| Criterion | Strong Evidence |
|---|---|
| Safety | Dry-run is default and file changes require an explicit flag |
| Clarity | `--help` explains arguments, defaults, and consequences |
| Testability | Parser, validation, and planner can be tested separately |
| Privacy | Output avoids unnecessary private paths and secret-like data |
| Reliability | Invalid input returns a nonzero exit code |
| Maintainability | Adding one option does not require rewriting the whole command |

## 🧪 Practice Tasks

1. Add a `--summary-format` option with choices `text` and `json`.
2. Add a `--include-hidden` flag, but leave it unused until the planner supports it.
3. Parse `["sample_files", "--output", "organized", "--apply"]` inside a small test or experiment.
4. Print a warning when `--apply` is not present.
5. Add help text that clearly says dry-run is the default.
6. Write a validation function that rejects a missing source folder.
7. Write one test that proves parser code does not move files.

## ✅ Knowledge Check

1. What is the difference between a positional argument and a flag?
2. Why should `--apply` be required before moving files?
3. What does `argparse` do when a required argument is missing?
4. Why is accepting `argv` useful for tests?
5. Why should a CLI avoid building shell command strings from user input?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: choices, default, help text, args.summary_format
END

TASK 2
BEGIN
  CONSIDER: action store_true, future planner behavior, clear naming
END

TASK 3
BEGIN
  CONSIDER: parse_args list, Path values, apply True
END

TASK 4
BEGIN
  CONSIDER: if not args.apply, preview message, no file changes
END

TASK 5
BEGIN
  CONSIDER: description, --apply help, default behavior
END

TASK 6
BEGIN
  CONSIDER: Path.exists, Path.is_dir, ValueError, clear message
END

TASK 7
BEGIN
  CONSIDER: parse_args only, no planner call, no filesystem mutation
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: position vs option, explicit consent, usage error, testability, command injection, validation boundary
END
```

## 🔗 Resources

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `argparse` tutorial](https://docs.python.org/3.14/howto/argparse.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `sys.argv` documentation](https://docs.python.org/3.14/library/sys.html#sys.argv)
- [Python 3.14 `sys.exit` documentation](https://docs.python.org/3.14/library/sys.html#sys.exit)

## 🧭 Takeaways

- A CLI turns typed user instructions into structured program input.
- `argparse` handles help, usage, conversion, and invalid input messages.
- Dry-run should be the default for file-changing tools.
- Python 3.14 improves `argparse` with suggestions and colored help support.
- Keep parsing separate from planning and file-moving behavior.
- Validate real-world filesystem safety after parsing.
- Return meaningful exit codes and keep output privacy-aware.
