# 02 - Paths, Folders, and Safe Save Locations

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `pathlib.Path` to describe local files and folders.
- Explain why save locations should be explicit.
- Create a small app data folder when it is missing.
- Reject unsafe or surprising file paths.
- Prepare a desktop tool for predictable local persistence.

## 🧠 Layman Explanation

A file path is an address. If you give the app a vague address, the app may save data somewhere surprising. If you give it a clear address, the app can find the same file later.

Desktop apps should be careful with file addresses because users care about where their work is stored. A notes app should not silently scatter files around the machine.

> Mental model: a path is a street address for data; a good app asks for or chooses the address clearly.

## 🌍 Why This Matters

Local desktop tools often begin with "just write a file." That is fine for a demo, but a workplace utility needs better habits. It should create folders deliberately, avoid overwriting unrelated files, and explain where data is stored.

This lesson keeps the pattern beginner-safe: no system folders, no shell commands, no hidden locations, and no real personal data. You will use a project-local folder for demos and tests.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| `Path` | Object for filesystem paths | `Path("app-data") / "notes.json"` |
| Parent folder | Folder containing a file | Create it before saving |
| Suffix | File extension | Accept `.json` for note data |
| Resolve | Turn a path into an absolute path | Compare paths safely |
| App data folder | Chosen storage location | Keep notes in one predictable place |

## 💻 Code Example

Save this as `safe_path_demo.py`.

```python
from pathlib import Path


def prepare_notes_path(base_folder: Path, filename: str) -> Path:
    clean_name = filename.strip()
    if not clean_name:
        raise ValueError("Choose a filename.")

    candidate = base_folder / clean_name
    if candidate.name != clean_name:
        raise ValueError("Use a simple filename, not a nested path.")
    if candidate.suffix != ".json":
        raise ValueError("Notes should be saved as a .json file.")

    base_folder.mkdir(parents=True, exist_ok=True)
    return candidate


def describe_path(path: Path) -> str:
    status = "exists" if path.exists() else "will be created"
    return f"{path} ({status})"


def main() -> None:
    notes_path = prepare_notes_path(Path("desktop-app-data"), "notes.json")
    print(describe_path(notes_path))


if __name__ == "__main__":
    main()
```

This example uses a project-local folder. Later, a production app may choose a user-specific application data folder, but the beginner pattern should stay visible and testable.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Accepting any path text | User may overwrite unrelated files | Accept simple names first |
| Saving in the current folder without saying so | User cannot find data | Print or display the chosen location |
| Forgetting to create the parent folder | Save fails at runtime | Call `mkdir()` deliberately |
| Letting a filename contain folders | Path traversal or confusion | Compare `candidate.name` to the input |
| Ignoring extensions | App may read the wrong format | Require `.json` for JSON records |

## 💡 Reminder

Make the safe path obvious before you write data. Surprising file writes break trust.

## 🧼 Clean-Code Lens

- Pass `Path` objects into functions instead of hardcoding global paths.
- Validate filenames before writing.
- Keep folder creation close to save-location preparation.
- Use clear error messages.
- Avoid teaching hidden system writes in beginner lessons.

## 🧪 Practice Tasks

1. Change the base folder name to `local-notes-data`.
2. Add a check that rejects filenames longer than 80 characters.
3. Add a function that prints the absolute save path.
4. Try an invalid filename such as `notes.txt` and explain the error.
5. Explain why a GUI should show the selected file location.

## ✅ Knowledge Check

1. Why does the example require a `.json` suffix?
2. What does `mkdir(parents=True, exist_ok=True)` help with?
3. Why does the function reject nested path text?
4. Why are project-local demo folders safer for learning?
5. What should a desktop app tell the user about saved data?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: Path argument, folder name, existing files
END

TASK 2
BEGIN
  CONSIDER: len(clean_name), ValueError, clear message
END

TASK 3
BEGIN
  CONSIDER: path.resolve, display only, no write needed
END

TASK 4
BEGIN
  CONSIDER: suffix check, .json requirement
END

TASK 5
BEGIN
  CONSIDER: user trust, recovery, backups, privacy
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: format contract, parent folders, path safety, visible demos, location transparency
END
```

## 🔗 Resources

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 file and directory access](https://docs.python.org/3.14/library/filesys.html)
- [Python 3.14 Tkinter dialogs documentation](https://docs.python.org/3.14/library/dialog.html)
- [TkDocs: Windows and dialogs](https://tkdocs.com/tutorial/windows.html)

## 🧭 Takeaways

- File paths are part of the user experience.
- `pathlib.Path` makes path code readable and testable.
- Beginner desktop apps should use visible, local save locations.
- Validate filenames before writing.
- The next step is storing structured note data in JSON.
