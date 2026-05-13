# 02 - Safe File Choices and Path Errors

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Validate a local file path before processing it.
- Explain why file dialogs are not enough by themselves.
- Use suffix, existence, file type, and size checks.
- Keep path error messages private and useful.
- Design a file-selection boundary that is safe to test without a GUI.

## 🧠 Layman Explanation

A file dialog is like letting the user point at a folder shelf. It helps them choose, but it does not prove the item is safe, readable, supported, or still present by the time the app uses it.

The app still needs a receiving desk. That desk checks: Is this a file? Is it the right kind? Is it too large? Can we read it? Are we about to overwrite something important?

> Mental model: a file dialog chooses a path; validation decides whether the app should trust it.

## 🌍 Why This Matters

Desktop utilities frequently open reports, invoices, CSV exports, notes, and settings files. A user may select a folder instead of a file, a huge export instead of a small sample, or a file that another app has locked. A secure, reliable tool checks the path before doing expensive or destructive work.

This lesson uses fictional local text files only. It does not inspect real personal data, use shell commands, or reach the network.

## 📚 Concept Walkthrough

| Check | Question | Why It Matters |
|---|---|---|
| Existence | Does the path currently exist? | Files can be moved after selection |
| File type | Is it a regular file? | Folders and devices need different handling |
| Suffix | Is the extension supported? | Avoid parsing the wrong format |
| Size | Is it within a safe teaching limit? | Prevent slow UI and memory pressure |
| Encoding | Can text be decoded as expected? | Avoid broken previews and confusing output |

## 💻 Code Example: A Testable File Boundary

This example writes a fictional local file in the current workspace, validates it, and prints a short preview.

```python
from dataclasses import dataclass
from pathlib import Path


MAX_TEXT_BYTES = 20_000
SUPPORTED_SUFFIXES = {".txt", ".md", ".log"}


@dataclass(frozen=True)
class FileSelection:
    path: Path
    display_name: str
    size_bytes: int


class FileChoiceError(ValueError):
    pass


def validate_text_file(path: Path) -> FileSelection:
    resolved = path.resolve()
    if not resolved.exists():
        raise FileChoiceError("Choose a file that still exists.")
    if not resolved.is_file():
        raise FileChoiceError("Choose a regular file, not a folder.")
    if resolved.suffix.casefold() not in SUPPORTED_SUFFIXES:
        raise FileChoiceError("Choose a .txt, .md, or .log file.")

    size = resolved.stat().st_size
    if size > MAX_TEXT_BYTES:
        raise FileChoiceError("Choose a smaller text file for this tool.")

    return FileSelection(path=resolved, display_name=resolved.name, size_bytes=size)


def read_preview(selection: FileSelection, limit: int = 120) -> str:
    if limit < 1:
        raise ValueError("limit must be at least 1.")
    text = selection.path.read_text(encoding="utf-8")
    return text[:limit]


def demo() -> None:
    folder = Path(".generated-desktop-gui-month07")
    folder.mkdir(exist_ok=True)
    sample = folder / "fictional-service-note.txt"
    sample.write_text("Fictional service note\nStatus: ready\n", encoding="utf-8")

    selection = validate_text_file(sample)
    print(f"Selected {selection.display_name} ({selection.size_bytes} bytes)")
    print(read_preview(selection))


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Trusting the dialog result blindly | The file may be gone, huge, or unsupported | Validate before processing |
| Checking only the extension | Extension can be misleading | Also check file type, size, and decoding |
| Showing full absolute paths by default | Leaks usernames and private folders | Use `path.name` in normal status text |
| Writing beside the input without asking | Accidental overwrite or clutter | Plan output path deliberately |
| Reading huge files in a click callback | UI freeze and memory pressure | Validate size and use bounded work |

## 💡 Reminder

Path validation is not distrust of the user. It is protection for the user's local data.

## 🧼 Clean-Code Lens

- Put file-choice checks in one function.
- Return a small record instead of passing raw strings everywhere.
- Keep GUI dialogs separate from validation rules.
- Use allowlists for supported file extensions.
- Keep examples local, fictional, and small.

## 🧪 Practice Tasks

1. Add `.csv` support while keeping the size limit.
2. Add a `readable_preview()` function that catches `UnicodeDecodeError`.
3. Reject empty files with a user-facing message.
4. Write a test plan for folder, missing-file, wrong-suffix, and oversized-file cases.
5. Explain why a full path should not appear in every status message.

## ✅ Knowledge Check

1. Why is a file dialog not a complete safety boundary?
2. What does `Path.is_file()` protect against?
3. Why should desktop examples limit file size?
4. What is an allowlist?
5. Why should validation logic be testable without a window?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: SUPPORTED_SUFFIXES, casefold, no parser yet
END

TASK 2
BEGIN
  CONSIDER: try/except UnicodeDecodeError, safe message, no raw bytes
END

TASK 3
BEGIN
  CONSIDER: stat().st_size, zero bytes, FileChoiceError
END

TASK 4
BEGIN
  CONSIDER: temporary workspace folder, expected exceptions, no GUI
END

TASK 5
BEGIN
  CONSIDER: privacy, usernames, folder names, least disclosure
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: selection vs validation, regular file, responsiveness, allowlist, testability
END
```

## 🔗 Resources

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 Tkinter dialogs documentation](https://docs.python.org/3.14/library/dialog.html)
- [Python 3.14 built-in exceptions documentation](https://docs.python.org/3.14/library/exceptions.html)
- [TkDocs: File dialogs](https://tkdocs.com/tutorial/windows.html#dialogs)

## 🧭 Takeaways

- Dialogs help users choose paths, but validation protects the workflow.
- Check existence, type, suffix, size, and decoding before processing.
- File messages should be useful without exposing private local details.
- Keep path checks outside the GUI so they are easy to test.
- Small local examples are safer and better for beginners.
