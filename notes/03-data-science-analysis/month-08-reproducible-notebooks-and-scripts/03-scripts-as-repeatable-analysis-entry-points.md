# Scripts As Repeatable Analysis Entry Points

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why a script is useful after notebook exploration.
- Build a small command-line entry point with `argparse`.
- Separate loading, analysis, reporting, and command-line parsing.
- Return clear exit behavior when inputs are invalid.
- Design scripts that can later run in a scheduler or CI job.

## 🧠 Layman Explanation

A notebook is good for exploring. A script is good for repeating. If a manager needs the same report every Monday, you do not want to click cells by hand. You want one command that reads the input, checks it, creates the output, and fails loudly when something is wrong.

> Key mental model: a script turns analysis from a memory task into a repeatable command.

## 🌍 Why This Matters

Professional reports often need scheduled refreshes, handoffs, code review, and automated checks. Scripts are easier to run from terminals, task schedulers, GitHub Actions, notebooks, and documentation. They also force you to make inputs and outputs explicit.

The script does not replace the notebook. A healthy workflow often starts in a notebook, moves stable logic into functions, then exposes the rerunnable path through a script.

## 📚 Concept Walkthrough

| Script Part | Purpose | Good Habit |
|---|---|---|
| `main()` | Owns command flow | Return an integer exit code |
| Parser | Defines arguments | Use clear names and help text |
| Loader | Reads input | Validate path and schema |
| Analyzer | Calculates metrics | Avoid printing inside calculations |
| Writer | Creates output | Make generated files predictable |
| Error message | Explains failure | Avoid leaking private data |

Scripts make assumptions visible. That visibility is what lets other tools run them.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {"team", "tickets", "resolved"}


def analyze_support_csv(input_path: Path) -> pd.DataFrame:
    frame = pd.read_csv(input_path)
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(sorted(missing))}")

    clean = frame.copy()
    clean["tickets"] = pd.to_numeric(clean["tickets"], errors="raise")
    clean["resolved"] = pd.to_numeric(clean["resolved"], errors="raise")
    clean["resolution_rate"] = clean["resolved"] / clean["tickets"]
    return clean.groupby("team", as_index=False).agg(
        tickets=("tickets", "sum"),
        resolved=("resolved", "sum"),
        average_resolution_rate=("resolution_rate", "mean"),
    )


def write_markdown_report(summary: pd.DataFrame, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Support Resolution Report", ""]
    for row in summary.itertuples(index=False):
        lines.append(
            f"- {row.team}: {int(row.resolved)} of {int(row.tickets)} ticket(s) "
            f"resolved; average rate {row.average_resolution_rate:.1%}."
        )
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build a support resolution report.")
    parser.add_argument("--input", required=True, type=Path, help="Input CSV path.")
    parser.add_argument("--output", required=True, type=Path, help="Output Markdown path.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        summary = analyze_support_csv(args.input)
        write_markdown_report(summary, args.output)
    except (OSError, ValueError) as error:
        parser.exit(status=2, message=f"report failed: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

This script has a command-line boundary, but the analysis functions remain reusable. Tests can call `analyze_support_csv()` and `main()` without opening a notebook.

## ⚠️ Common Mistakes

- Hard-coding local paths like `C:\Users\Me\Desktop\final.csv`.
- Printing the final report instead of writing a stable artifact.
- Catching every exception and hiding the real problem.
- Letting calculations read command-line arguments directly.
- Returning success even when the output was not created.

## 💡 Reminder

If a report matters, it should have one command that can rebuild it.

## 🧼 Clean-Code Lens

- Keep `main()` thin.
- Use `Path` objects instead of manual string path joins.
- Validate input before creating output.
- Keep report text aggregate and public-safe.
- Return nonzero status for expected user-facing failures.

## 🧪 Practice Tasks

1. Add a `--minimum-rate` option that warns about low resolution rates.
2. Add `--month` and filter the input by a month column.
3. Add a test that calls `main()` with a temporary input file.
4. Write a separate CSV output beside the Markdown report.
5. Add a `--dry-run` option that validates inputs without writing files.

## ✅ Knowledge Check

1. Why is a script useful after notebook exploration?
2. Why should `main()` return an integer?
3. Why should analysis functions avoid reading command-line arguments directly?
4. What does `argparse` provide for users?
5. Why is hard-coding private local paths a problem?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: rerun command, exit status, separation, help and parsing, portability/privacy
  WATCH: manual clicks and hidden file locations
END

PRACTICE
BEGIN
  ADD: option, month filter, main test, second output, dry run
  KEEP: thin main and explicit artifacts
END
```

## 🔗 Resources

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [pandas IO tools documentation](https://pandas.pydata.org/pandas-docs/stable/user_guide/io.html)
- [pandas `read_csv` documentation](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.read_csv.html)

## 🧭 Takeaways

- Scripts make repeated analysis easier to run, review, and schedule.
- Command-line parsing belongs at the edge of the program.
- Stable report artifacts are better than manual notebook-only outputs.
