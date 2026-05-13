# argparse For Installable Tools

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `argparse` to build a clear command interface for an installable tool.
- Choose positional arguments, options, choices, and defaults intentionally.
- Validate local paths without reading private folders by accident.
- Keep help text stable enough for documentation and tests.

## 🧠 Layman Explanation

An argument parser is the form at the front desk. It tells users what information the tool needs, checks that the answers fit the expected shape, and gives helpful directions when something is missing.

> Key mental model: `argparse` turns raw command text into named Python values that the rest of your program can trust more carefully.

The parser should not contain every business rule. It should handle command shape, basic types, choices, and help. Deeper validation belongs in normal functions that are easier to test.

## 🌍 Why This Matters

Installed tools are used by people who may not know your source tree. They need `--help`, clear errors, predictable option names, and safe defaults. Good `argparse` design saves support time and makes automation easier to maintain.

For Python 3.14, `ArgumentParser` includes options such as `suggest_on_error` and `color`. In course examples, `color=False` keeps output deterministic for screenshots and tests.

## 📚 Concept Walkthrough

| Parser Feature | Use It For | Example |
|---|---|---|
| Positional argument | Required main input | `source` |
| Optional flag | Named setting | `--format json` |
| Choices | Small allowed vocabulary | `text`, `json` |
| Type conversion | Basic numeric parsing | `--limit 10` |
| Help text | User guidance | `help="Maximum rows to show."` |

## 💻 Code Example

This example parses arguments for a fictional report tool. It validates that output stays inside a contained `generated/` folder.

```python
from __future__ import annotations

import argparse
import json
from pathlib import Path


SAFE_OUTPUT_ROOT = Path("generated/month04-argparse-output")
SAMPLE_ROWS = [
    {"team": "billing", "open": 4},
    {"team": "platform", "open": 7},
    {"team": "support", "open": 2},
]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ticket-report",
        description="Write a fictional support-ticket report.",
        suggest_on_error=True,
        color=False,
    )
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--limit", type=int, default=3, help="Maximum number of teams to include.")
    parser.add_argument("--output", default="report.txt", help="Output file name inside generated output.")
    return parser


def safe_output_path(file_name: str) -> Path:
    candidate = (SAFE_OUTPUT_ROOT / file_name).resolve()
    root = SAFE_OUTPUT_ROOT.resolve()
    if root != candidate and root not in candidate.parents:
        raise ValueError("output must stay inside generated/month04-argparse-output")
    if candidate.suffix.lower() not in {".txt", ".json"}:
        raise ValueError("output must end with .txt or .json")
    return candidate


def render_rows(rows: list[dict[str, int | str]], report_format: str) -> str:
    if report_format == "json":
        return json.dumps(rows, indent=2, sort_keys=True)
    return "\n".join(f"{row['team']}: {row['open']} open" for row in rows)


def run(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.limit < 1:
        print("error: --limit must be at least 1")
        return 2

    try:
        output_path = safe_output_path(args.output)
    except ValueError as error:
        print(f"error: {error}")
        return 2

    rows = SAMPLE_ROWS[: args.limit]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_rows(rows, args.format) + "\n", encoding="utf-8")
    print(f"wrote: {output_path.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
```

## ⚠️ Common Mistakes

- Using one-letter options for settings that need clear documentation.
- Letting `--output ../../private.txt` write outside the project workspace.
- Accepting any string when the tool really supports only a few choices.
- Testing exact colored help output that may vary by terminal.
- Putting expensive work inside the parser builder.

## 💡 Reminder

The parser should make the command understandable. Validation functions should make the command safe.

## 🧼 Clean-Code Lens

- Keep parser construction in one function.
- Use `choices` for small fixed vocabularies.
- Validate path boundaries before writing files.
- Use deterministic help output when writing tests or lessons.

## 🧪 Practice Tasks

1. Add a `--sort` option with choices `team` and `open`.
2. Change the default output extension when `--format json` is selected.
3. Add a validation check that rejects absolute output paths.
4. Write a test idea for `--limit 0` without running the shell.

## ✅ Knowledge Check

1. What does `choices` protect against?
2. Why should output paths be resolved before writing?
3. Why is `color=False` useful in course examples?
4. What belongs in `argparse` and what belongs in custom validation?
5. Why should installable tools have clear `--help` text?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  ADD: parser option
  CHOICES: team, open
  APPLY: sort before render
END

TASK 2
BEGIN
  IF: format json and default output
  USE: .json suffix
END

TASK 3
BEGIN
  CHECK: Path(file_name).is_absolute
  REJECT: absolute path
END

TASK 4
BEGIN
  CALL: run with argument list
  EXPECT: exit code 2
  AVOID: real shell dependency
END
```

## 🔗 Resources

- [Official Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python Packaging User Guide: Creating executable scripts](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/#creating-executable-scripts)

## 🧭 Takeaways

- `argparse` gives installed tools a predictable user interface.
- Safe CLIs validate paths before writing.
- Parser design should favor clarity over clever shortcuts.
- Testable CLIs accept argument lists rather than depending only on the real shell.

