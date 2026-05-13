# Portable Paths, Separators, And Line Endings

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `pathlib` to build paths without manual separators.
- Validate that output paths stay inside a workspace.
- Write UTF-8 text reports with predictable newline behavior.
- Explain why hard-coded absolute paths break automation.
- Identify path and text-output risks in cross-platform scripts.

## 🧠 Layman Explanation

A path is an address. Windows and Linux write addresses differently, but Python can carry the address in a structured object so you do not have to glue the punctuation together by hand.

> Key mental model: treat paths as paths until the final moment you must display them.

## 🌍 Why This Matters

Cross-platform scripts often fail because they contain `"C:\\Users\\..."`, `"/home/..."`, or `"folder/file.txt"` in the wrong place. They also create noisy diffs when one machine writes `\r\n` and another writes `\n`.

Professional automation keeps paths relative to a workspace, validates boundaries, and writes reports with explicit encoding.

## 📚 Concept Walkthrough

| Concept | Plain Meaning | Safer Habit |
|---|---|---|
| `Path` object | A structured filesystem address | Use `/` operator or methods to join pieces. |
| Workspace root | The folder a script is allowed to touch | Resolve and compare paths before writing. |
| Relative path | A path interpreted from another folder | Normalize it against the workspace. |
| Encoding | How text becomes bytes | Use `encoding="utf-8"`. |
| Newline | How lines end in a file | Use `newline="\n"` for stable generated reports. |

## 💻 Code Example

This example writes a report only when the requested destination stays inside the workspace.

```python
from __future__ import annotations

from pathlib import Path


def resolve_inside_workspace(workspace: Path, relative_output: str) -> Path:
    root = workspace.resolve()
    target = (root / relative_output).resolve()
    if root != target and root not in target.parents:
        raise ValueError("output path escapes the workspace")
    return target


def write_text_report(workspace: Path, relative_output: str, lines: list[str]) -> Path:
    target = resolve_inside_workspace(workspace, relative_output)
    target.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(lines) + "\n"
    target.write_text(body, encoding="utf-8", newline="\n")
    return target


if __name__ == "__main__":
    workspace = Path(".verification-temp") / "month10-paths"
    workspace.mkdir(parents=True, exist_ok=True)
    report_path = write_text_report(
        workspace,
        "reports/summary.txt",
        ["Cross-platform report", "Status: ok"],
    )
    print(report_path.relative_to(workspace.resolve()))
```

The code never manually inserts `\` or `/`. It also refuses paths such as `"../outside.txt"` because generated automation should not escape its approved workspace.

## ⚠️ Common Mistakes

- Building paths with string concatenation.
- Assuming the current working directory is always the project folder.
- Writing reports beside source files without validating the destination.
- Logging absolute local paths when a relative path is enough.
- Letting each machine choose its own output newline style for generated reports.

## 💡 Reminder

Use `Path` for path behavior and strings for display text.

## 🧼 Clean-Code Lens

- Pass a workspace root explicitly.
- Resolve paths before checking boundaries.
- Keep output paths relative unless there is a reviewed reason for absolute paths.
- Create parent folders intentionally.
- Use UTF-8 and stable newlines for generated reports.

## 🧪 Practice Tasks

1. Add a rule that rejects empty output filenames.
2. Write a report into `logs/run.txt` and print only the relative path.
3. Test that `"../escape.txt"` raises `ValueError`.
4. Add a `safe_display_path` function that returns a workspace-relative path.
5. Explain why generated reports should not include full home-directory paths.

## ✅ Knowledge Check

1. Why is `Path("reports") / "summary.txt"` more portable than `"reports/summary.txt"`?
2. What does `resolve()` help the script check?
3. Why should a script validate that output stays inside its workspace?
4. Why does `encoding="utf-8"` matter for generated reports?
5. What problem can inconsistent line endings cause in version control?

## 🔑 Answer-Key Pointers

```text
CHECKS
BEGIN
  CONSIDER: Path object, resolved root, parent containment, UTF-8, stable newline
  WATCH: string paths, absolute leaks, current-directory assumptions
END
```

## 🔗 Resources

- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `os.path` documentation](https://docs.python.org/3.14/library/os.path.html)
- [Official Python 3.14 text file I/O tutorial](https://docs.python.org/3.14/tutorial/inputoutput.html#reading-and-writing-files)

## 🧭 Takeaways

- `pathlib` removes most separator problems.
- Workspace boundary checks protect local files.
- Generated text should use explicit encoding and predictable newlines.
