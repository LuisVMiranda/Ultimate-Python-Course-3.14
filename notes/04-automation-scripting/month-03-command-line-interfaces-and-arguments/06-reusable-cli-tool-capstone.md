# 06 - Reusable CLI Tool Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a reusable CLI tool with safe defaults.
- Use `argparse` subcommands, options, flags, and validation.
- Generate a Markdown report from folder contents.
- Keep preview mode separate from write mode.
- Test parser behavior, validation, report rendering, and file output.

## 🧠 Layman Explanation

This capstone builds `reportpack`, a small command-line tool that inspects a folder of text files and creates a lightweight report. It previews by default and writes a report only when the user explicitly asks.

The point is not to create the fanciest report. The point is to build a command that another person could trust, document, test, and reuse.

> Key mental model: a reusable CLI tool should make the safe action easy and the risky action explicit.

## 🌍 Why This Matters

This project mirrors practical automation work: checking exported logs, summarizing notes, preparing review evidence, or building a small internal helper for a team. Entry-level automation roles often need exactly this kind of tool.

The professional version handles paths carefully, avoids destructive defaults, returns exit codes, and has tests. Those habits matter more than adding many features.

## 📚 Concept Walkthrough

| Component | Responsibility |
|---|---|
| `ReportConfig` | Stores validated command settings |
| `FileSummary` | Represents metrics for one text file |
| `build_parser()` | Defines the command contract |
| `validate_args()` | Checks workspace, source, output, and limits |
| `summarize_file()` | Counts lines, words, and TODO markers |
| `render_markdown()` | Creates human-readable report text |
| `run_scan()` | Runs preview/write behavior |
| Tests | Prove safe behavior and report correctness |

The tool scans only text-like files by extension. It does not delete, move, or rewrite source files.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import shutil
import unittest
from dataclasses import dataclass
from pathlib import Path


SUCCESS = 0
USAGE_ERROR = 2
TEXT_EXTENSIONS = {".md", ".txt", ".log"}


@dataclass(frozen=True)
class ReportConfig:
    workspace: Path
    source: Path
    output: Path
    limit: int
    write: bool


@dataclass(frozen=True)
class FileSummary:
    name: str
    line_count: int
    word_count: int
    todo_count: int


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="reportpack",
        description="Preview or write a Markdown report for text files.",
        allow_abbrev=False,
        color=False,
    )
    subcommands = parser.add_subparsers(dest="command", required=True)
    scan = subcommands.add_parser("scan", help="Scan a folder and build a report preview.")
    scan.add_argument("workspace", type=Path, help="Approved workspace root.")
    scan.add_argument("source", type=Path, help="Folder to scan inside the workspace.")
    scan.add_argument("--output", type=Path, default=Path("reportpack-summary.md"))
    scan.add_argument("--limit", type=int, default=100)
    scan.add_argument("--write", action="store_true", help="Write the Markdown report to --output.")
    scan.set_defaults(handler=handle_scan)
    return parser


def path_is_inside(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
    except ValueError:
        return False
    return True


def validate_args(args: argparse.Namespace) -> ReportConfig:
    workspace = args.workspace.resolve()
    source = args.source.resolve()
    output = args.output
    if not output.is_absolute():
        output = workspace / output
    output = output.resolve()

    if not workspace.exists() or not workspace.is_dir():
        raise ValueError("Workspace must be an existing folder.")
    if not source.exists() or not source.is_dir():
        raise ValueError("Source must be an existing folder.")
    if not path_is_inside(source, workspace):
        raise ValueError("Source must stay inside the workspace.")
    if not path_is_inside(output, workspace):
        raise ValueError("Output must stay inside the workspace.")
    if output.resolve() == source.resolve():
        raise ValueError("Output must be a file path, not the source folder.")
    if args.limit < 1 or args.limit > 1000:
        raise ValueError("Limit must be between 1 and 1000.")

    return ReportConfig(workspace, source, output, args.limit, args.write)


def iter_text_files(source: Path, limit: int) -> list[Path]:
    files = [
        path
        for path in sorted(source.iterdir())
        if path.is_file() and path.suffix.casefold() in TEXT_EXTENSIONS
    ]
    return files[:limit]


def summarize_file(path: Path) -> FileSummary:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    words = text.split()
    todo_count = sum(1 for line in lines if "todo" in line.casefold())
    return FileSummary(path.name, len(lines), len(words), todo_count)


def render_markdown(source: Path, summaries: list[FileSummary], write_mode: bool) -> str:
    total_lines = sum(summary.line_count for summary in summaries)
    total_words = sum(summary.word_count for summary in summaries)
    total_todos = sum(summary.todo_count for summary in summaries)
    mode = "write" if write_mode else "preview"
    rows = [
        "| File | Lines | Words | TODOs |",
        "|---|---:|---:|---:|",
    ]
    rows.extend(
        f"| `{summary.name}` | {summary.line_count} | {summary.word_count} | {summary.todo_count} |"
        for summary in summaries
    )
    return "\n".join(
        [
            f"# ReportPack Summary: {source.name}",
            "",
            f"- Mode: `{mode}`",
            f"- Files scanned: {len(summaries)}",
            f"- Total lines: {total_lines}",
            f"- Total words: {total_words}",
            f"- TODO markers: {total_todos}",
            "",
            "## Files",
            "",
            *rows,
            "",
            "## Review Notes",
            "",
            "- Source files were read, not modified.",
            "- Preview mode does not write an output file.",
            "- Review TODO counts before sharing the report.",
        ]
    )


def run_scan(config: ReportConfig) -> str:
    summaries = [summarize_file(path) for path in iter_text_files(config.source, config.limit)]
    report = render_markdown(config.source, summaries, config.write)
    if config.write:
        config.output.parent.mkdir(parents=True, exist_ok=True)
        config.output.write_text(report, encoding="utf-8")
    return report


def handle_scan(args: argparse.Namespace) -> int:
    try:
        config = validate_args(args)
    except ValueError as error:
        print(f"Error: {error}")
        return USAGE_ERROR
    print(run_scan(config))
    return SUCCESS


def main(arguments: list[str]) -> int:
    args = build_parser().parse_args(arguments)
    return args.handler(args)


class ReportPackTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "automation-m03-l06"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.source = self.workspace / "notes"
        self.source.mkdir(parents=True)
        (self.source / "alpha.md").write_text("TODO: review\nShip report\n", encoding="utf-8")
        (self.source / "beta.txt").write_text("Clean inputs\n", encoding="utf-8")
        (self.source / "private.csv").write_text("ignore,this\n", encoding="utf-8")

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_parser_accepts_scan_command(self) -> None:
        args = build_parser().parse_args(["scan", str(self.workspace), str(self.source)])
        self.assertEqual("scan", args.command)
        self.assertFalse(args.write)

    def test_validation_rejects_source_outside_workspace(self) -> None:
        outside = self.workspace.parent
        args = build_parser().parse_args(["scan", str(self.workspace), str(outside)])
        with self.assertRaisesRegex(ValueError, "inside"):
            validate_args(args)

    def test_preview_does_not_write_report(self) -> None:
        output_arg = Path("out") / "summary.md"
        args = build_parser().parse_args(["scan", str(self.workspace), str(self.source), "--output", str(output_arg)])
        config = validate_args(args)
        report = run_scan(config)
        self.assertIn("Files scanned: 2", report)
        self.assertFalse(config.output.exists())

    def test_write_mode_creates_report(self) -> None:
        output_arg = Path("out") / "summary.md"
        args = build_parser().parse_args(
            ["scan", str(self.workspace), str(self.source), "--output", str(output_arg), "--write"]
        )
        config = validate_args(args)
        report = run_scan(config)
        self.assertTrue(config.output.exists())
        self.assertEqual(report, config.output.read_text(encoding="utf-8"))

    def test_summary_counts_lines_words_and_todos(self) -> None:
        summary = summarize_file(self.source / "alpha.md")
        self.assertEqual(2, summary.line_count)
        self.assertEqual(4, summary.word_count)
        self.assertEqual(1, summary.todo_count)


if __name__ == "__main__":
    unittest.main()
```

The capstone accepts paths from the command line, but it validates them before scanning or writing. It keeps preview mode as the default and requires `--write` before creating a report file.

## ⚠️ Common Mistakes

- Writing the report by default instead of previewing first.
- Allowing output paths outside the approved workspace.
- Counting every file extension as text.
- Printing raw private file contents into the report.
- Testing only the final command and not the validation helpers.
- Returning success after a validation error.

## 💡 Reminder

A useful CLI tool is not only the code that does the work. It is the command contract, validation rules, evidence output, tests, and documentation together.

## 🧼 Clean-Code Lens

- Keep command parsing, validation, scanning, rendering, and writing separate.
- Use data classes for validated settings and summary records.
- Keep preview mode side-effect-free.
- Restrict output to the workspace.
- Return `2` for user-fixable command problems.
- Test both preview and write modes.

## 🧪 Practice Tasks

1. Add a `--format` option with `markdown` as the first supported value.
2. Add a `--include-log` flag and decide whether `.log` files should be included by default.
3. Add a JSON manifest output in write mode.
4. Add a test for invalid `--limit 0`.
5. Write a README section with preview, write, and exit-code examples.

## ✅ Knowledge Check

1. Why does `reportpack` preview by default?
2. Which function prevents source and output paths from leaving the workspace?
3. Why does the report include counts instead of full file contents?
4. Why does the capstone use `main(arguments)` instead of reading the terminal everywhere?
5. What should return code `2` mean for this tool?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: safe default, path_is_inside and validate_args, privacy and concise evidence, testability, user input problem
END

PRACTICE
BEGIN
  EXTEND: choices, file extension policy, JSON evidence, limit validation, README usage
  VERIFY: preview no write, write creates file, invalid paths rejected
END
```

## 🔗 Resources

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `sys` documentation](https://docs.python.org/3.14/library/sys.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Reusable CLIs need safe defaults and clear contracts.
- `argparse` handles command shape; validation handles business and safety rules.
- Path validation protects real files and private folders.
- Reports should summarize evidence without exposing raw contents.
- Tests make a CLI safe enough to document and reuse.
