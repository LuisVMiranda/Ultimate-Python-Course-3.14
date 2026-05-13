# 04 - Subcommands and Reusable CLI Structure

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain when a CLI needs subcommands.
- Build an `argparse` parser with subcommands.
- Route parsed commands to small handler functions.
- Keep command handlers separate from reusable core logic.
- Design CLI structure that can grow without becoming tangled.

## 🧠 Layman Explanation

A subcommand is a command inside a tool. If the program is a toolbox, subcommands are the tools inside it: `scan`, `report`, `clean`, or `verify`.

Without subcommands, a growing CLI often becomes a pile of flags where every option might or might not apply. Subcommands let each action have its own small set of arguments.

> Key mental model: subcommands keep different jobs from fighting over the same option list.

## 🌍 Why This Matters

Reusable automation tools rarely stay as one action forever. A file report tool might start with `scan`, then add `summary`, then add `write-report`. A good structure lets the tool grow without breaking existing commands.

Professional CLI code usually has layers: parser construction, command routing, handler functions, core logic, and output rendering. This is not extra ceremony. It makes the tool easier to test and safer to change.

## 📚 Concept Walkthrough

| Layer | Responsibility | Example |
|---|---|---|
| Parser | Defines command contract | `build_parser()` |
| Subparser | Defines one action | `scan`, `summary` |
| Handler | Converts parsed values into work | `handle_scan(args)` |
| Core logic | Performs reusable calculation | `summarize_names()` |
| Renderer | Turns results into text | `render_summary()` |

Each layer should know only what it needs. Core logic should not care whether values came from a terminal, a test, or another Python function.

## 💻 Code Example

```python
from __future__ import annotations

import argparse


def summarize_names(names: list[str]) -> str:
    cleaned = [name.strip() for name in names if name.strip()]
    return f"{len(cleaned)} names: {', '.join(cleaned)}"


def handle_summary(args: argparse.Namespace) -> int:
    print(summarize_names(args.names))
    return 0


def handle_count(args: argparse.Namespace) -> int:
    cleaned = [name for name in args.names if name.strip()]
    print(len(cleaned))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="nametool",
        description="Demonstrate small reusable subcommands.",
        allow_abbrev=False,
        color=False,
    )
    subcommands = parser.add_subparsers(dest="command", required=True)

    summary = subcommands.add_parser("summary", help="Show a readable name summary.")
    summary.add_argument("names", nargs="+")
    summary.set_defaults(handler=handle_summary)

    count = subcommands.add_parser("count", help="Count non-empty names.")
    count.add_argument("names", nargs="+")
    count.set_defaults(handler=handle_count)

    return parser


def main(arguments: list[str]) -> int:
    parser = build_parser()
    args = parser.parse_args(arguments)
    return args.handler(args)


if __name__ == "__main__":
    exit_code = main(["summary", "Ana", "Ben"])
    print(f"Exit code: {exit_code}")
```

The parser attaches a handler to each subcommand with `set_defaults()`. The `main()` function does not need a long `if`/`elif` chain because the parsed command already knows its handler.

## ⚠️ Common Mistakes

- Adding many unrelated flags to one command instead of creating subcommands.
- Making handler functions do parsing again.
- Printing inside core logic that should be reusable.
- Letting one subcommand accidentally depend on another subcommand's options.
- Forgetting `required=True` on subparsers when the tool needs an action.
- Changing command names casually after people may have automated them.

## 💡 Reminder

Use subcommands when your tool has more than one clear action. Keep each action small and documented.

## 🧼 Clean-Code Lens

- Keep parser setup in one place.
- Keep each handler focused on one command.
- Move calculations into plain functions.
- Avoid global mutable state for parsed arguments.
- Name commands with verbs or clear nouns.
- Treat command names as compatibility commitments.

## 🧪 Practice Tasks

1. Add a `validate` subcommand to a CLI design.
2. Move a printed calculation into a pure function.
3. Give each subcommand one required argument and one optional flag.
4. Write a help summary for each subcommand.
5. Explain which parts of the example are easiest to unit test and why.

## ✅ Knowledge Check

1. When is a subcommand better than another flag?
2. What does `set_defaults(handler=...)` accomplish?
3. Why should core logic avoid direct terminal printing?
4. Why can command names become compatibility commitments?
5. What does `required=True` do for subparsers?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: separate actions, routing function, reusable tests, scripts may depend on names, require a selected command
END

PRACTICE
BEGIN
  DESIGN: parser, subcommands, handlers, pure functions, help text
  VERIFY: one command works without another command's options
END
```

## 🔗 Resources

- [Python 3.14 `argparse`: Subcommands](https://docs.python.org/3.14/library/argparse.html#sub-commands)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Subcommands organize tools with multiple actions.
- Handlers keep command routing explicit.
- Core logic should remain reusable outside the terminal.
- Small CLI layers make testing easier.
- CLI names and behavior should change carefully once documented.
