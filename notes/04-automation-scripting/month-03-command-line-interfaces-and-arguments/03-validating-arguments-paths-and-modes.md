# 03 - Validating Arguments, Paths, and Modes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Validate command-line values after parsing.
- Check user-provided paths before reading or writing files.
- Design safe modes such as preview, write, and strict.
- Raise useful errors without exposing private machine details.
- Keep validation rules close to the boundary of the CLI.

## 🧠 Layman Explanation

Parsing asks, "Did the user type the command in the right shape?" Validation asks, "Is this value safe and meaningful for this program?"

A parsed path is not automatically a safe path. It might point to a missing folder, the wrong workspace, a file instead of a directory, or a location where the tool should not write. Validation is the checkpoint before the program touches real files.

> Key mental model: parsing gives values names; validation decides whether those values are allowed.

## 🌍 Why This Matters

Automation tools often receive paths, modes, file names, limits, and filters from the command line. Those inputs might come from a teammate, a scheduler, a CI variable, or a copied command from documentation. A safe CLI does not assume every argument is trustworthy.

This is especially important for scripts that inspect folders or write outputs. A small path mistake can overwrite the wrong report, scan private files, or create confusing evidence.

## 📚 Concept Walkthrough

| Validation Target | Good Question | Safe Response |
|---|---|---|
| Input folder | Does it exist and is it a directory? | Stop with a user-facing error. |
| Workspace boundary | Is the folder under the approved root? | Reject paths outside the workspace. |
| Output folder | Is it separate from raw inputs? | Require a different destination. |
| Mode | Is the requested mode allowed? | Use `choices` and extra checks. |
| Limit | Is the number reasonable? | Reject zero, negative, or excessive values. |

`argparse` can handle simple shape validation with `type` and `choices`. Your own functions should handle business and safety validation.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ScanConfig:
    workspace: Path
    source: Path
    mode: str
    limit: int


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="safe-scan",
        description="Validate a folder before scanning it.",
        allow_abbrev=False,
        color=False,
    )
    parser.add_argument("workspace", type=Path, help="Approved workspace root.")
    parser.add_argument("source", type=Path, help="Folder to scan inside the workspace.")
    parser.add_argument("--mode", choices=("preview", "write"), default="preview")
    parser.add_argument("--limit", type=int, default=50)
    return parser


def is_relative_to(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
    except ValueError:
        return False
    return True


def validate_config(args: argparse.Namespace) -> ScanConfig:
    workspace = args.workspace.resolve()
    source = args.source.resolve()

    if not workspace.exists() or not workspace.is_dir():
        raise ValueError("Workspace must be an existing folder.")
    if not source.exists() or not source.is_dir():
        raise ValueError("Source must be an existing folder.")
    if not is_relative_to(source, workspace):
        raise ValueError("Source must stay inside the approved workspace.")
    if args.limit < 1 or args.limit > 500:
        raise ValueError("Limit must be between 1 and 500.")

    return ScanConfig(workspace=workspace, source=source, mode=args.mode, limit=args.limit)


if __name__ == "__main__":
    demo_root = Path(".verification-temp") / "automation-m03-l03"
    demo_source = demo_root / "reports"
    demo_source.mkdir(parents=True, exist_ok=True)
    parsed = build_parser().parse_args([str(demo_root), str(demo_source), "--limit", "10"])
    config = validate_config(parsed)
    print(config.mode)
    print(config.limit)
```

The helper `is_relative_to()` keeps the approved workspace check readable. The program resolves both paths before comparing them, then reports a simple user-facing error rather than printing a long private absolute path.

## ⚠️ Common Mistakes

- Assuming `type=Path` means the path exists or is safe.
- Letting an output folder be the same as the input folder.
- Accepting negative or huge numeric limits.
- Printing full private local paths in public reports.
- Using a `--write` mode without a preview mode.
- Catching validation errors too late, after files have already changed.

## 💡 Reminder

Validate paths before scanning, reading, writing, moving, or deleting anything.

## 🧼 Clean-Code Lens

- Parse first, validate second, act third.
- Store validated values in a small configuration data class.
- Keep path boundary checks in named helpers.
- Use `choices` for simple mode validation.
- Use explicit numeric ranges for limits.
- Keep validation messages useful but not overly revealing.

## 🧪 Practice Tasks

1. Add an `output_folder` argument and require it to be different from `source`.
2. Reject source folders whose names begin with `_private`.
3. Add a `--strict` flag that turns warnings into validation errors.
4. Write three invalid argument examples and explain the expected error.
5. Add tests for `is_relative_to()` using a workspace-local folder.

## ✅ Knowledge Check

1. Why is `type=Path` not enough validation?
2. Why should source paths stay inside an approved workspace?
3. What is the difference between parser `choices` and custom validation?
4. Why should validation happen before file writes?
5. Why are user-facing validation messages usually better than raw tracebacks?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: object conversion only, boundary safety, shape vs business rule, prevent side effects, readable recovery
END

PRACTICE
BEGIN
  CHECK: resolve paths, compare parents, reject private folder, strict flag, workspace-local tests
  WATCH: leaking absolute paths, scanning too early
END
```

## 🔗 Resources

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Parsing and validation are different responsibilities.
- Path arguments are security and reliability boundaries.
- Safe tools reject bad inputs before touching files.
- Validated configuration objects make later code simpler.
- Preview-first modes reduce the cost of mistakes.
