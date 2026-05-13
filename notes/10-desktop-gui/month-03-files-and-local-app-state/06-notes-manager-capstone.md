# 06 - Notes Manager Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small Tkinter notes manager from a tested file-backed core.
- Add, save, load, and list local notes.
- Keep JSON persistence separate from the GUI.
- Run a demo and tests without opening the GUI.
- Launch the desktop app only with an explicit `--show` flag.

## 🧠 Layman Explanation

This capstone is a small notebook app. The user writes a title and body, saves the note, and sees a list of saved note titles. The app remembers notes by writing them to a local JSON file.

The professional part is the boundary. The note store owns records and files. Tkinter owns the window. Tests prove the note store without touching the GUI.

> Mental model: the GUI is the writing desk; the store is the notebook that survives after the desk is closed.

## 🌍 Why This Matters

Notes managers, checklist tools, local trackers, and small workplace utilities all depend on local app state. Even a simple desktop app should handle first launch, save paths, invalid data, and tests deliberately.

This capstone stays intentionally local. It does not sync to a server, collect real private notes, run shell commands, or hide data in a system folder. Those choices keep the learning goal focused on file-backed state and safe desktop structure.

## 📚 Capstone Architecture

| Layer | Responsibility | Example |
|---|---|---|
| Data model | Represent accepted notes | `Note` |
| Store | Add, load, save, summarize | `NoteStore` |
| Recovery message | Explain load results | `LoadResult` |
| GUI class | Build fields and connect buttons | `NotesManagerApp` |
| CLI entry point | Choose demo, tests, or GUI | default, `--test`, `--show` |

## 💻 Complete Capstone

Save this as `notes_manager.py`.

```python
import argparse
import json
import tkinter as tk
import unittest
from dataclasses import dataclass
from pathlib import Path
from tkinter import ttk


MAX_TITLE_LENGTH = 60
MAX_BODY_LENGTH = 400


@dataclass(frozen=True)
class Note:
    title: str
    body: str

    def to_dict(self) -> dict[str, str]:
        return {"title": self.title, "body": self.body}

    @classmethod
    def from_text(cls, title: str, body: str) -> "Note":
        clean_title = " ".join(title.strip().split())
        clean_body = body.strip()
        if not clean_title:
            raise ValueError("Title is required.")
        if len(clean_title) > MAX_TITLE_LENGTH:
            raise ValueError("Title must be 60 characters or fewer.")
        if not clean_body:
            raise ValueError("Body is required.")
        if len(clean_body) > MAX_BODY_LENGTH:
            raise ValueError("Body must be 400 characters or fewer.")
        return cls(clean_title, clean_body)

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "Note":
        title = data.get("title")
        body = data.get("body")
        if not isinstance(title, str) or not isinstance(body, str):
            raise ValueError("Each note needs text title and body fields.")
        return cls.from_text(title, body)


@dataclass(frozen=True)
class LoadResult:
    loaded_count: int
    message: str


class NoteStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.notes: list[Note] = []

    def add(self, title: str, body: str) -> Note:
        note = Note.from_text(title, body)
        self.notes.append(note)
        return note

    def titles(self) -> list[str]:
        return [note.title for note in self.notes]

    def count(self) -> int:
        return len(self.notes)

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = [note.to_dict() for note in self.notes]
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load(self) -> LoadResult:
        if not self.path.exists():
            self.notes = []
            return LoadResult(0, "No saved notes yet.")

        try:
            raw_items = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            self.notes = []
            raise ValueError("Could not read the notes file.") from exc

        if not isinstance(raw_items, list):
            self.notes = []
            raise ValueError("The notes file should contain a list.")

        loaded: list[Note] = []
        for item in raw_items:
            if not isinstance(item, dict):
                raise ValueError("Each saved note should be a record.")
            loaded.append(Note.from_dict(item))

        self.notes = loaded
        return LoadResult(len(self.notes), f"Loaded {len(self.notes)} notes.")


class NotesManagerApp:
    def __init__(self, root: tk.Tk, store: NoteStore) -> None:
        self.store = store
        self.title_text = tk.StringVar()
        self.status_text = tk.StringVar(value="Add a note, then save.")
        self.count_text = tk.StringVar(value="Notes: 0")

        root.title("Local Notes Manager")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        main = ttk.Frame(root, padding=16)
        main.grid(row=0, column=0, sticky="nsew")
        main.columnconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)

        self.build_editor(main)
        self.build_list(main)
        self.build_actions(main)
        self.try_load()

    def build_editor(self, parent: ttk.Frame) -> None:
        editor = ttk.LabelFrame(parent, text="New Note", padding=12)
        editor.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        editor.columnconfigure(1, weight=1)

        ttk.Label(editor, text="Title").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(editor, textvariable=self.title_text).grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Label(editor, text="Body").grid(row=1, column=0, sticky="nw", padx=(0, 8), pady=4)
        self.body_text = tk.Text(editor, height=6, width=44, wrap="word")
        self.body_text.grid(row=1, column=1, sticky="ew", pady=4)

    def build_list(self, parent: ttk.Frame) -> None:
        listing = ttk.LabelFrame(parent, text="Saved Notes", padding=12)
        listing.grid(row=1, column=0, sticky="nsew")
        listing.columnconfigure(0, weight=1)
        listing.rowconfigure(0, weight=1)

        self.notes_list = tk.Listbox(listing, height=6)
        self.notes_list.grid(row=0, column=0, sticky="nsew")

    def build_actions(self, parent: ttk.Frame) -> None:
        actions = ttk.Frame(parent)
        actions.grid(row=2, column=0, sticky="ew", pady=(12, 0))
        actions.columnconfigure(4, weight=1)

        ttk.Button(actions, text="Add", command=self.handle_add).grid(row=0, column=0, padx=(0, 8))
        ttk.Button(actions, text="Save", command=self.handle_save).grid(row=0, column=1, padx=(0, 8))
        ttk.Button(actions, text="Load", command=self.handle_load).grid(row=0, column=2, padx=(0, 8))
        ttk.Button(actions, text="Clear", command=self.clear_editor).grid(row=0, column=3)
        ttk.Label(actions, textvariable=self.count_text).grid(row=0, column=4, sticky="e")
        ttk.Label(parent, textvariable=self.status_text).grid(row=3, column=0, sticky="w", pady=(12, 0))

    def refresh_list(self) -> None:
        self.notes_list.delete(0, tk.END)
        for title in self.store.titles():
            self.notes_list.insert(tk.END, title)
        self.count_text.set(f"Notes: {self.store.count()}")

    def body_value(self) -> str:
        return self.body_text.get("1.0", tk.END).strip()

    def clear_editor(self) -> None:
        self.title_text.set("")
        self.body_text.delete("1.0", tk.END)

    def try_load(self) -> None:
        try:
            result = self.store.load()
        except ValueError as exc:
            self.status_text.set(str(exc))
            self.refresh_list()
            return
        self.status_text.set(result.message)
        self.refresh_list()

    def handle_add(self) -> None:
        try:
            note = self.store.add(self.title_text.get(), self.body_value())
        except ValueError as exc:
            self.status_text.set(str(exc))
            return
        self.status_text.set(f"Added {note.title}. Save to keep it after closing.")
        self.clear_editor()
        self.refresh_list()

    def handle_save(self) -> None:
        try:
            self.store.save()
        except OSError:
            self.status_text.set("Could not save notes. Choose a writable location.")
            return
        self.status_text.set(f"Saved {self.store.count()} notes to {self.store.path}.")

    def handle_load(self) -> None:
        self.try_load()


def fresh_test_folder(name: str) -> Path:
    folder = Path(".generated-notes-manager-tests") / name
    folder.mkdir(parents=True, exist_ok=True)
    for path in folder.glob("*"):
        if path.is_file():
            path.unlink()
    return folder


class CapstoneTests(unittest.TestCase):
    def test_note_validation_normalizes_title(self) -> None:
        note = Note.from_text("  Supply   List  ", "Count labels.")
        self.assertEqual(note, Note("Supply List", "Count labels."))

    def test_note_validation_rejects_blank_body(self) -> None:
        with self.assertRaises(ValueError):
            Note.from_text("Supply List", "   ")

    def test_store_save_and_load_round_trip(self) -> None:
        path = fresh_test_folder("round-trip") / "notes.json"
        store = NoteStore(path)
        store.add("Inventory", "Count labels.")
        store.save()

        reloaded = NoteStore(path)
        self.assertEqual(reloaded.load().loaded_count, 1)
        self.assertEqual(reloaded.titles(), ["Inventory"])

    def test_missing_file_loads_empty_store(self) -> None:
        store = NoteStore(fresh_test_folder("missing") / "missing.json")
        result = store.load()
        self.assertEqual(result.message, "No saved notes yet.")
        self.assertEqual(store.count(), 0)

    def test_invalid_json_is_reported(self) -> None:
        path = fresh_test_folder("invalid-json") / "notes.json"
        path.write_text("{broken", encoding="utf-8")
        store = NoteStore(path)
        with self.assertRaises(ValueError):
            store.load()


def run_demo(data_path: Path) -> None:
    store = NoteStore(data_path)
    store.add("Inventory", "Count replacement labels before Friday.")
    store.add("Follow up", "Confirm the new checklist owner.")
    store.save()
    loaded = NoteStore(data_path)
    result = loaded.load()
    print(result.message)
    print(", ".join(loaded.titles()))


def run_tests() -> None:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CapstoneTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="open the desktop GUI")
    parser.add_argument("--test", action="store_true", help="run capstone tests")
    parser.add_argument("--data", type=Path, default=Path("desktop-app-data") / "notes.json")
    args = parser.parse_args()

    if args.test:
        run_tests()
        return

    if not args.show:
        run_demo(args.data)
        return

    root = tk.Tk()
    NotesManagerApp(root, NoteStore(args.data))
    root.mainloop()


if __name__ == "__main__":
    main()
```

## 🧪 Verification Workflow

| Command | What It Proves | Window Opens? |
|---|---|---|
| `python notes_manager.py` | Demo path saves and reloads local notes | No |
| `python notes_manager.py --test` | Store and validation tests pass | No |
| `python notes_manager.py --show` | GUI launches for manual inspection | Yes |
| `python notes_manager.py --data practice-notes.json --show` | User chooses a visible local data file | Yes |

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Saving notes only in widget text | Data disappears after closing | Store accepted notes in `NoteStore` |
| Launching GUI during automated tests | Tests can hang | Keep `--show` explicit |
| Hiding file errors | User thinks notes were saved | Show clear status messages |
| Saving real sensitive notes in demos | Privacy risk | Use fictional practice notes |
| Letting GUI code parse JSON | Hard to test and maintain | Keep persistence in the store |

## 💡 Reminder

The capstone is not "done" when a window opens. It is done when the local state survives, tests pass, and the GUI workflow is clear enough for a user.

## 🧼 Clean-Code Lens

- Keep note validation in `Note`.
- Keep file persistence in `NoteStore`.
- Keep widget wiring in `NotesManagerApp`.
- Keep launch modes explicit.
- Keep file paths visible and configurable.

## 🧪 Practice Tasks

1. Add a `category` field and show it in the list.
2. Add a "Delete selected note" button.
3. Add a test that saves and loads three notes.
4. Add a manual checklist for opening, adding, saving, closing, reopening, and loading.
5. Decide what should change before storing real personal notes.

## ✅ Knowledge Check

1. Why does the capstone keep `NoteStore` separate from `NotesManagerApp`?
2. Which parts can be tested without a window?
3. Why is `--show` separate from the default run?
4. What does the save/load round trip prove?
5. What privacy habit should a notes manager teach?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass field, to_dict, from_dict, list display text
END

TASK 2
BEGIN
  CONSIDER: Listbox selection, remove from notes list, refresh, save
END

TASK 3
BEGIN
  CONSIDER: generated test folder, three add calls, save, reload, titles
END

TASK 4
BEGIN
  CONSIDER: --show, add note, save, close, reopen, load, status text
END

TASK 5
BEGIN
  CONSIDER: encryption, backups, permissions, data minimization, export, deletion
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: separation of concerns, Note and NoteStore, automation safety, persistence proof, fictional minimal data
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [TkDocs: Text widget](https://tkdocs.com/tutorial/text.html)

## 🧭 Takeaways

- A file-backed desktop app needs state, storage, feedback, and tests.
- JSON is a reasonable first storage format for small local records.
- File paths should be explicit and user-visible.
- GUI launch should stay separate from automated checks.
- This capstone prepares learners for lists, dialogs, settings, storage patterns, and packaging.
