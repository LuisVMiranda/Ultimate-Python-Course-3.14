# 05 - Testing File-Backed State Without a Window

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test local file persistence without launching Tkinter.
- Use workspace-local generated folders for isolated tests.
- Verify save, load, missing-file, and broken-file behavior.
- Keep GUI tests out of beginner automation.
- Explain why desktop apps need both logic tests and manual GUI checks.

## 🧠 Layman Explanation

Testing a file-backed desktop app is like checking the filing cabinet before checking the front desk. You can prove the app stores and retrieves data correctly without opening the window.

The GUI still needs manual inspection, but the file rules should not depend on a human clicking buttons.

> Mental model: test the storage room with code; inspect the customer counter with your eyes.

## 🌍 Why This Matters

Automated checks should be reliable. If a test opens a GUI window, it may hang on a headless machine, a CI runner, or a developer laptop where nobody is watching. Professional desktop projects keep most logic in testable modules and reserve GUI launch for explicit manual review.

This lesson uses a workspace-local generated test folder so tests do not touch a learner's real notes or depend on a system temp directory. Each test gets a small folder that the helper clears before use.

## 📚 Concept Walkthrough

| Test Target | What It Proves | Needs a Window? |
|---|---|---|
| Save then load | Persistence round trip works | No |
| Missing file | First launch is safe | No |
| Broken JSON | Recovery path works | No |
| Validation | Bad records are rejected | No |
| Widget layout | Human workflow looks right | Yes, manual |

## 💻 Code Example

Save this as `testable_note_store.py`.

```python
import json
import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Note:
    title: str
    body: str

    def to_dict(self) -> dict[str, str]:
        return {"title": self.title, "body": self.body}

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "Note":
        title = data.get("title", "").strip()
        body = data.get("body", "").strip()
        if not title or not body:
            raise ValueError("Each note needs a title and body.")
        return cls(title, body)


class NoteStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.notes: list[Note] = []

    def add(self, title: str, body: str) -> None:
        self.notes.append(Note.from_dict({"title": title, "body": body}))

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = [note.to_dict() for note in self.notes]
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load(self) -> str:
        if not self.path.exists():
            self.notes = []
            return "No saved notes yet."
        raw_items = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(raw_items, list):
            raise ValueError("The notes file should contain a list.")
        self.notes = [Note.from_dict(item) for item in raw_items if isinstance(item, dict)]
        return f"Loaded {len(self.notes)} notes."


def fresh_test_folder(name: str) -> Path:
    folder = Path(".generated-note-store-tests") / name
    folder.mkdir(parents=True, exist_ok=True)
    for path in folder.glob("*"):
        if path.is_file():
            path.unlink()
    return folder


class NoteStoreTests(unittest.TestCase):
    def test_save_and_load_round_trip(self) -> None:
        path = fresh_test_folder("round-trip") / "notes.json"
        store = NoteStore(path)
        store.add("Inventory", "Count labels.")
        store.save()

        reloaded = NoteStore(path)
        self.assertEqual(reloaded.load(), "Loaded 1 notes.")
        self.assertEqual(reloaded.notes, [Note("Inventory", "Count labels.")])

    def test_missing_file_starts_empty(self) -> None:
        store = NoteStore(fresh_test_folder("missing") / "missing.json")
        self.assertEqual(store.load(), "No saved notes yet.")
        self.assertEqual(store.notes, [])

    def test_wrong_shape_is_rejected(self) -> None:
        path = fresh_test_folder("wrong-shape") / "notes.json"
        path.write_text('{"title": "Not a list"}', encoding="utf-8")
        store = NoteStore(path)
        with self.assertRaises(ValueError):
            store.load()


def main() -> None:
    unittest.main(verbosity=2)


if __name__ == "__main__":
    main()
```

These tests prove the storage layer. They do not prove that button placement, tab order, or visual feedback feels good.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Opening a GUI in unit tests | Tests may hang | Test ordinary Python logic |
| Writing tests into real app folders | Learner data may be changed | Use generated test folders |
| Testing only the happy path | Broken files still crash | Include missing and malformed files |
| Assuming JSON shape is correct | Bad files enter app state | Assert expected structure |
| Skipping manual GUI review | App may work but feel awkward | Add a separate checklist |

## 💡 Reminder

Automated tests should prove the core. Manual GUI review should prove the human workflow.

## 🧼 Clean-Code Lens

- Inject file paths into stores.
- Keep tests isolated from real user data.
- Keep generated test folders inside the project workspace.
- Test round trips, not just one-way saves.
- Keep expected messages stable and useful.
- Avoid hidden dependency on the current working directory.

## 🧪 Practice Tasks

1. Add a test for a blank title.
2. Add a test that saves two notes.
3. Add a `count()` method and test it.
4. Add a manual GUI checklist for the future capstone.
5. Explain why generated test folders are safer than tests in a real notes folder.

## ✅ Knowledge Check

1. Why does the test use generated folders instead of the real notes folder?
2. What does a save/load round trip prove?
3. Why should the store receive a path instead of choosing one globally?
4. Why are GUI layout checks not ideal for beginner unit tests?
5. Which file error cases should a notes manager test?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: store.add blank title, ValueError
END

TASK 2
BEGIN
  CONSIDER: two add calls, save, reload, expected list
END

TASK 3
BEGIN
  CONSIDER: return len(self.notes), missing file, after add
END

TASK 4
BEGIN
  CONSIDER: open window, add note, save, reload, error message, tab order
END

TASK 5
BEGIN
  CONSIDER: isolation, privacy, repeatability, cleanup
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: isolated filesystem, persistence proof, dependency injection, manual UX, missing malformed invalid
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)

## 🧭 Takeaways

- File-backed desktop logic can be tested without a GUI.
- Generated test folders protect real learner data.
- Round-trip tests prove save and load behavior together.
- Manual GUI checks still matter.
- The capstone combines tested storage with an explicit Tkinter interface.
