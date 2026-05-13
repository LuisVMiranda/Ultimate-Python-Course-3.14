# 04 - Loading, Recovery, and User-Safe Errors

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why loading files needs recovery paths.
- Distinguish missing files from damaged files.
- Return user-safe messages instead of raw tracebacks.
- Preserve damaged data by moving it aside before starting fresh.
- Keep recovery behavior testable without a GUI.

## 🧠 Layman Explanation

Opening a saved file is like opening a folder on a desk. Sometimes the folder is not there yet. Sometimes it is there but the papers inside are damaged or in the wrong order.

A careful desktop app handles those cases differently. A missing file on first launch is normal. A damaged file deserves a clear warning and a safe fallback.

> Mental model: "no file yet" is a starting point; "bad file" is a recovery event.

## 🌍 Why This Matters

Users do not care that `json.loads()` raised a decoding exception. They care whether their notes are safe and what to do next. A professional desktop app should translate technical failures into useful messages while avoiding silent data loss.

This lesson keeps recovery local and simple. It does not delete a damaged file. It renames it with a backup suffix and starts with an empty note list, so a user or developer can inspect the original later.

## 📚 Concept Walkthrough

| Situation | Meaning | Safe Response |
|---|---|---|
| Missing file | First launch or no saved notes | Start with an empty list |
| Empty file | File exists but has no valid JSON | Move aside and start fresh |
| Invalid JSON | Text is not JSON | Move aside and show a message |
| Wrong shape | JSON is valid but not a note list | Move aside and show a message |
| Permission error | App cannot read or write | Show a clear user-safe error |

## 💻 Code Example

Save this as `notes_recovery_demo.py`.

```python
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class LoadResult:
    notes: list[str]
    message: str


def backup_path(path: Path) -> Path:
    return path.with_suffix(path.suffix + ".broken")


def load_note_titles(path: Path) -> LoadResult:
    if not path.exists():
        return LoadResult([], "No saved notes yet.")

    try:
        raw_items = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        target = backup_path(path)
        path.replace(target)
        return LoadResult([], f"Could not read notes. A backup was saved to {target.name}.")

    if not isinstance(raw_items, list) or not all(isinstance(item, str) for item in raw_items):
        target = backup_path(path)
        path.replace(target)
        return LoadResult([], f"Notes file had an unexpected shape. A backup was saved to {target.name}.")

    return LoadResult(raw_items, f"Loaded {len(raw_items)} notes.")


def main() -> None:
    path = Path("desktop-app-data") / "broken-note-titles.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("{broken json", encoding="utf-8")
    result = load_note_titles(path)
    print(result.message)
    backup_path(path).unlink(missing_ok=True)


if __name__ == "__main__":
    main()
```

This example moves a broken file aside. It does not pretend the data loaded successfully.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Treating missing files as crashes | First launch feels broken | Return an empty store |
| Deleting damaged files | Possible data loss | Move the file aside |
| Showing raw exceptions to users | Confusing and sometimes sensitive | Use plain messages |
| Catching every exception silently | Real bugs disappear | Catch expected file/JSON errors |
| Continuing after bad data | App state becomes unreliable | Start fresh after backup |

## 💡 Reminder

Recovery code should be honest: say what happened, preserve what you can, and continue only with valid state.

## 🧼 Clean-Code Lens

- Return a result object instead of mixing data and UI messages.
- Keep backup naming in one helper.
- Catch expected exceptions narrowly.
- Avoid logging full note bodies in error messages.
- Let GUI code display the message without owning recovery logic.

## 🧪 Practice Tasks

1. Change the backup suffix to include `.backup`.
2. Add a branch for an empty file.
3. Add a test-style example for a wrong JSON shape.
4. Explain why deleting the broken file would be risky.
5. Design a user message for a permission failure.

## ✅ Knowledge Check

1. Why is a missing notes file not automatically an error?
2. What is the difference between invalid JSON and wrong-shape JSON?
3. Why does the example use `path.replace()`?
4. Why should user-safe messages avoid full note contents?
5. Why should recovery logic stay outside the GUI callback?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: with_suffix, original suffix, backup naming
END

TASK 2
BEGIN
  CONSIDER: read_text returns blank, JSONDecodeError, same recovery path
END

TASK 3
BEGIN
  CONSIDER: write dictionary, call loader, expect empty notes and message
END

TASK 4
BEGIN
  CONSIDER: user work, inspection, restore path
END

TASK 5
BEGIN
  CONSIDER: cannot access file, choose another location, avoid traceback
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: first launch, syntax versus schema, preserve backup, privacy, testable recovery
END
```

## 🔗 Resources

- [Python 3.14 `json` exceptions and decoding](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` reading and writing files](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Python 3.14 `tkinter.messagebox` documentation](https://docs.python.org/3.14/library/tkinter.messagebox.html)

## 🧭 Takeaways

- Loading is a user-facing workflow, not just a file operation.
- Missing files and damaged files deserve different behavior.
- Recovery should preserve data when possible.
- Error messages should guide the user without exposing private content.
- The next lesson verifies file-backed state without opening a desktop window.
