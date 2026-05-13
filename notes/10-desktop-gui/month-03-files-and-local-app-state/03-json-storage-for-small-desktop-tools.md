# 03 - JSON Storage for Small Desktop Tools

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why JSON is useful for small local desktop records.
- Save a list of note records to a JSON file.
- Load notes back into Python objects.
- Handle empty stores without special GUI code.
- Avoid unsafe serialization choices for beginner apps.

## 🧠 Layman Explanation

JSON is a plain text format for structured data. It looks a lot like Python dictionaries and lists, but it is a file format that many tools can read.

For a beginner notes manager, JSON is a good first storage format because learners can open the file, inspect it, and understand what the app saved.

> Mental model: JSON is a tidy storage box for simple lists, dictionaries, strings, numbers, booleans, and empty values.

## 🌍 Why This Matters

Small desktop tools often do not need a database at first. A notes manager, checklist tool, or local settings editor may start with one JSON file. The professional habit is not "always use JSON." The professional habit is choosing the smallest storage format that fits the current job and keeping the storage rules easy to replace later.

This lesson avoids `pickle` because it can execute code when loading untrusted data. JSON is safer for beginner storage because it represents data, not Python objects with behavior.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| JSON object | Key-value record | One note as title/body/category |
| JSON array | Ordered list | List of notes |
| Dump | Write Python data as JSON | Save notes |
| Load | Read JSON into Python data | Restore notes |
| Schema expectation | Shape the app expects | Each item has title and body |

## 💻 Code Example

Save this as `json_notes_demo.py`.

```python
import json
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


def save_notes(path: Path, notes: list[Note]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [note.to_dict() for note in notes]
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load_notes(path: Path) -> list[Note]:
    if not path.exists():
        return []
    raw_items = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw_items, list):
        raise ValueError("The notes file should contain a list.")
    return [Note.from_dict(item) for item in raw_items if isinstance(item, dict)]


def main() -> None:
    path = Path("desktop-app-data") / "json-notes-demo.json"
    notes = [Note("Inventory", "Count replacement labels before Friday.")]
    save_notes(path, notes)
    loaded = load_notes(path)
    print(loaded[0].title)
    path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
```

The demo writes a local file and then removes it. In a real notes app, the file should stay because persistence is the point.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Saving dataclasses directly | JSON does not know custom objects | Convert to dictionaries |
| Loading without shape checks | Broken files cause confusing errors | Check for a list and known fields |
| Using `pickle` for user-editable files | Unsafe with untrusted data | Prefer JSON for simple records |
| Writing without encoding | Cross-platform surprises | Use `encoding="utf-8"` |
| Treating JSON like a database | Slow or fragile for large data | Move to SQLite in later months |

## 💡 Reminder

JSON is a good first storage format when the data is small, simple, and worth inspecting as text.

## 🧼 Clean-Code Lens

- Keep JSON conversion near the record model.
- Keep file operations in named functions.
- Keep GUI widgets out of storage functions.
- Validate the shape of loaded data.
- Keep error messages understandable for future UI feedback.

## 🧪 Practice Tasks

1. Add a `category` field to each saved note.
2. Add a function that counts notes after loading.
3. Change the demo so it saves two notes.
4. Add a check that rejects files containing a dictionary instead of a list.
5. Explain when JSON is no longer enough for an app.

## ✅ Knowledge Check

1. Why does `save_notes()` convert notes into dictionaries?
2. Why does `load_notes()` return an empty list for a missing file?
3. What does `encoding="utf-8"` make explicit?
4. Why is `pickle` a poor beginner choice for local user files?
5. What kind of future app might need SQLite instead of JSON?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass field, to_dict, from_dict, default category
END

TASK 2
BEGIN
  CONSIDER: len(load_notes(path)), missing file
END

TASK 3
BEGIN
  CONSIDER: list with two Note objects, save, load
END

TASK 4
BEGIN
  CONSIDER: isinstance(raw_items, list), ValueError
END

TASK 5
BEGIN
  CONSIDER: many records, querying, concurrent updates, relationships
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: JSON-friendly data, first launch, explicit text encoding, untrusted code loading, database needs
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `pickle` documentation](https://docs.python.org/3.14/library/pickle.html)

## 🧭 Takeaways

- JSON works well for small local records.
- Convert custom objects into plain dictionaries before saving.
- Load-time validation protects the app from confusing file problems.
- JSON is not a replacement for every database use case.
- The next lesson turns storage errors into user-safe recovery behavior.
