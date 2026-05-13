# 03 - File Dialogs and Safe Path Choices

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what file dialogs do in a desktop application.
- Use file dialog results as untrusted input.
- Validate selected paths before reading files.
- Limit examples to local, fictional, low-risk data.
- Keep file-selection policy testable without opening a dialog.

## 🧠 Layman Explanation

A file dialog is the familiar window where the user chooses a file to open or a location to save. It feels safe because the operating system shows it, but the selected path is still user input.

Your app must still ask: Does the file exist? Is it the kind of file this app knows how to read? Is it too large for a beginner example? Can errors be explained safely?

> Mental model: the dialog chooses a path; validation decides whether the app should trust that path.

## 🌍 Why This Matters

Desktop tools often work with local files: reports, notes, exports, logs, CSVs, or text drafts. File dialogs make this workflow natural. They also create security and reliability boundaries.

Real apps need stronger controls around sensitive files, permissions, backups, audit trails, and data classification. Beginner lessons should model the habit early by validating paths and keeping examples local.

## 📚 Concept Walkthrough

| Concern | Question | Beginner Policy |
|---|---|---|
| Existence | Does this path point to a file? | Reject missing paths for open operations |
| Type | Is this a supported extension? | Accept only `.txt` in this lesson |
| Size | Is it small enough for a simple UI? | Reject very large files |
| Privacy | Does the sample contain real data? | Use fictional generated content |
| Error handling | Can the user recover? | Show a safe message and keep app state unchanged |

## 💻 Code Example

Save this as `safe_text_file_paths.py`.

```python
from pathlib import Path


MAX_TEXT_BYTES = 50_000


def validate_text_file_for_open(path: Path, max_bytes: int = MAX_TEXT_BYTES) -> Path:
    candidate = path.expanduser()
    if not candidate.exists():
        raise ValueError("The selected file does not exist.")
    if not candidate.is_file():
        raise ValueError("The selected path is not a file.")
    if candidate.suffix.casefold() != ".txt":
        raise ValueError("Only .txt files are supported in this beginner tool.")
    if candidate.stat().st_size > max_bytes:
        raise ValueError("The selected text file is too large for this simple viewer.")
    return candidate


def read_small_text(path: Path) -> str:
    safe_path = validate_text_file_for_open(path)
    return safe_path.read_text(encoding="utf-8")


def write_sample_file(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("Fictional support note\nFollow up on training laptop setup.\n", encoding="utf-8")


def main() -> None:
    sample_path = Path(".generated-desktop-gui-month05") / "support-note.txt"
    write_sample_file(sample_path)
    print(read_small_text(sample_path).splitlines()[0])


if __name__ == "__main__":
    main()
```

In the GUI version, a file dialog can call this same validation layer after the user chooses a path:

```python
from pathlib import Path
from tkinter import filedialog


def ask_for_text_path(parent) -> Path | None:
    selected = filedialog.askopenfilename(
        parent=parent,
        title="Open text file",
        filetypes=[("Text files", "*.txt")],
    )
    if not selected:
        return None
    return validate_text_file_for_open(Path(selected))
```

The dialog helps the user choose. The validation function still protects the app.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Reading the selected path immediately | Bad files crash the app | Validate first |
| Accepting every extension | App tries to parse unknown data | Use file type filters and path checks |
| Loading huge files in a UI callback | App freezes | Set size limits and defer heavy work |
| Using real private files in examples | Privacy leak | Generate fictional sample files |
| Treating dialog cancellation as an error | Annoying workflow | Leave state unchanged |

## 💡 Reminder

File dialogs improve usability, but they do not remove the need for input validation.

## 🧼 Clean-Code Lens

- Keep file dialog code thin.
- Keep path validation in a reusable function.
- Keep file size limits explicit.
- Keep sample data fictional.
- Keep UI state unchanged when validation fails.

## 🧪 Practice Tasks

1. Add support for `.md` files while keeping `.txt` support.
2. Add a validation check that rejects empty files.
3. Write a function that returns a user-safe error message from `ValueError`.
4. Draft a save-path policy for a generated report.
5. Explain why a file dialog's `filetypes` option is not enough by itself.

## ✅ Knowledge Check

1. Why should a selected file path be treated as user input?
2. What does the size limit protect in a beginner desktop app?
3. Why is cancellation not an error?
4. What is the difference between a file dialog filter and path validation?
5. What privacy rule should sample desktop files follow?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: suffix in {".txt", ".md"}, clear error message
END

TASK 2
BEGIN
  CONSIDER: stat().st_size == 0, ValueError
END

TASK 3
BEGIN
  CONSIDER: except ValueError as exc, str(exc), no stack trace
END

TASK 4
BEGIN
  CONSIDER: suffix, parent folder, overwrite confirmation, encoding
END

TASK 5
BEGIN
  CONSIDER: filters guide selection, validation enforces policy
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: user choice, UI responsiveness, no state change, defense in depth, fictional data
END
```

## 🔗 Resources

- [Python 3.14 Tkinter dialogs documentation](https://docs.python.org/3.14/library/dialog.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 Reading and Writing Files tutorial](https://docs.python.org/3.14/tutorial/inputoutput.html#reading-and-writing-files)

## 🧭 Takeaways

- File dialogs are usability tools, not security tools.
- Validate existence, type, and size before reading.
- Keep file operations small and explicit in beginner GUIs.
- Treat cancellation as a normal user path.
- The next lesson stores app preferences in a local settings file.
