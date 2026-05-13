# 02 - `argparse` Foundations and Helpful Usage

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a basic `argparse.ArgumentParser`.
- Add positional arguments, options, flags, defaults, and choices.
- Parse argument lists without depending directly on the live terminal.
- Use Python 3.14 help behavior responsibly.
- Write beginner-friendly help text for reusable automation tools.

## 🧠 Layman Explanation

`argparse` is Python's standard tool for turning typed command words into structured values your program can use. It is like a receptionist for your script: it checks what the user asked for, explains how to ask correctly, and hands your program a tidy object.

Without `argparse`, beginners often write fragile code like "the first word means this and the second word means that." `argparse` gives that structure names, help messages, validation, and errors.

> Key mental model: `argparse` turns messy command text into a clear `Namespace`.

## 🌍 Why This Matters

Professional scripts are often run by teammates, scheduled jobs, or future-you. Helpful usage text prevents repeated questions. Clear parser definitions also make it easier to test command behavior without launching a separate process.

Python 3.14 includes `ArgumentParser` parameters such as `suggest_on_error` and `color`, and its default program name now reflects how `__main__` was actually executed. For beginner tools, this course keeps parser setup explicit and avoids relying on terminal color for meaning.

## 📚 Concept Walkthrough

| `argparse` Feature | Meaning | Example |
|---|---|---|
| `ArgumentParser` | Object that defines the CLI contract | `argparse.ArgumentParser(...)` |
| Positional argument | Required value by position | `source` |
| Option | Named value | `--limit 10` |
| Flag | Boolean switch | `--verbose` |
| `choices` | Allowed values | `--format text/json` |
| `default` | Value when option is omitted | `default="text"` |
| `Namespace` | Parsed result object | `args.source` |

Good parser design uses the command line as documentation. A teammate should be able to run `tool --help` and understand what the tool expects.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="folder-summary",
        description="Preview a folder summary without changing files.",
        allow_abbrev=False,
        suggest_on_error=True,
        color=False,
    )
    parser.add_argument("source", type=Path, help="Folder to inspect.")
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format for the preview.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Maximum number of file names to show.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show extra review details.",
    )
    return parser


def parse_demo(arguments: list[str]) -> argparse.Namespace:
    parser = build_parser()
    return parser.parse_args(arguments)


if __name__ == "__main__":
    args = parse_demo(["reports", "--format", "json", "--limit", "5", "--verbose"])
    print(args.source)
    print(args.format)
    print(args.limit)
    print(args.verbose)
```

Notice that `parse_demo()` receives a list of strings. That makes the example easy to test because it does not need to read the real terminal arguments.

## ⚠️ Common Mistakes

- Parsing `sys.argv` deep inside business logic.
- Using `type=bool`, which does not behave like most beginners expect for flags.
- Allowing abbreviated long options when clarity matters.
- Forgetting `choices` for small allowed sets.
- Writing help text that says what the variable is, but not what the user should provide.
- Treating terminal color as the only signal for errors or warnings.

## 💡 Reminder

Use `action="store_true"` for on/off flags. Use `type=` for values that must become numbers, paths, or other simple types.

## 🧼 Clean-Code Lens

- Put parser construction in a dedicated `build_parser()` function.
- Use `allow_abbrev=False` when accidental option shortening could confuse users.
- Use `choices` for modes such as `text`, `json`, or `markdown`.
- Keep help text short but specific.
- Parse arguments once near the program boundary.
- Pass parsed values into normal functions that can be tested.

## 🧪 Practice Tasks

1. Add a `--sort` option with choices `name` and `modified`.
2. Add a `--include-hidden` flag that defaults to `False`.
3. Write help text for a `--max-size` option.
4. Parse two example argument lists without using the live terminal.
5. Explain why `allow_abbrev=False` can prevent confusing automation mistakes.

## ✅ Knowledge Check

1. What object does `parse_args()` return?
2. Why should parser construction live in its own function?
3. Why is `choices` useful for mode arguments?
4. Why should boolean flags use `store_true` or a related action?
5. What changed in Python 3.14 that is relevant to parser help and suggestions?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: Namespace, testable parser function, allowed modes, bool conversion trap, suggest_on_error and color
END

PRACTICE
BEGIN
  EXTEND: add_argument, choices, action store_true, type int, parse list of strings
  REVIEW: help output, defaults, invalid values
END
```

## 🔗 Resources

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `argparse` tutorial](https://docs.python.org/3.14/howto/argparse.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- `argparse` gives command-line tools a structured contract.
- Parser setup should be explicit and testable.
- Positional arguments, options, flags, defaults, and choices solve different problems.
- Python 3.14 parser suggestions can improve user experience, but clear design still matters.
- Helpful `--help` output is part of the product, not an afterthought.
