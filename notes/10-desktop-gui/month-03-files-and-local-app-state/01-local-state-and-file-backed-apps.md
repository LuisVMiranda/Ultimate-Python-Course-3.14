# 01 - Local State and File-Backed Apps

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain local app state in plain language.
- Separate temporary screen state from data that should survive after closing the app.
- Model a note with a small dataclass.
- Convert app records into plain dictionaries for storage.
- Identify privacy and maintainability risks in file-backed desktop tools.

## 🧠 Layman Explanation

A desktop app has a memory problem. While the window is open, it can remember what the user typed, clicked, or selected. When the app closes, that memory disappears unless the app writes the important parts somewhere.

Local app state is the app's notebook. It records the things the app needs next time: notes, settings, recent choices, small task lists, or draft work.

> Mental model: widgets are what the user is touching right now; local state is what the app must remember after the window is gone.

## 🌍 Why This Matters

File-backed desktop tools are common in real workplaces. A lab technician may keep sample notes, an operations worker may track checklist items, and a small internal tool may remember local settings. These apps must be predictable because users trust them with work.

The risk is that beginners often mix everything together: widget values, validation, file paths, JSON data, and error messages in one callback. That makes the app hard to test and easy to break. Professional desktop code separates the record model from the GUI and the file layer.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Desktop Example |
|---|---|---|
| Screen state | What the window shows right now | Text currently typed into an entry |
| App state | Data the app manages | A list of accepted notes |
| Persistent state | Data saved after closing | Notes written to `notes.json` |
| Serialization | Turning objects into storage-friendly values | Dataclass to dictionary |
| Privacy boundary | The line between harmless sample data and personal data | Fictional notes only in examples |

## 💻 Code Example

Save this as `note_state_demo.py`.

```python
from dataclasses import dataclass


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
        if not title:
            raise ValueError("A note needs a title.")
        if not body:
            raise ValueError("A note needs a body.")
        return cls(title=title, body=body)


def summarize_notes(notes: list[Note]) -> str:
    if not notes:
        return "No notes yet."
    return "\n".join(f"- {note.title}" for note in notes)


def main() -> None:
    raw_notes = [
        {"title": "Call supplier", "body": "Ask about replacement labels."},
        {"title": "Update checklist", "body": "Add a closing-time review step."},
    ]
    notes = [Note.from_dict(item) for item in raw_notes]
    print(summarize_notes(notes))
    print(notes[0].to_dict())


if __name__ == "__main__":
    main()
```

This example has no GUI yet. That is intentional. A desktop app becomes easier to build when the data rules work before the window exists.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Treating widget text as the only state | Data disappears or becomes hard to save | Copy accepted values into a model |
| Saving unvalidated text | Bad records keep returning after restart | Validate before storing |
| Using real private examples | Privacy risk in screenshots, repos, and logs | Use fictional local notes |
| Hiding data rules in callbacks | Rules are hard to test | Use ordinary functions and classes |
| Saving everything the user typed | Overcollection | Save only what the app needs |

## 💡 Reminder

Before writing a file-backed GUI, decide what the app must remember and what can stay temporary.

## 🧼 Clean-Code Lens

- Keep record classes small.
- Keep conversion methods explicit.
- Validate saved records when loading them back.
- Avoid hidden global lists for app data.
- Keep GUI widgets separate from business records.

## 🧪 Practice Tasks

1. Add a `category` field to the `Note` dataclass.
2. Update `to_dict()` so it includes the category.
3. Update `from_dict()` so blank categories become `"general"`.
4. Add a function that returns only note titles.
5. Explain which values should not be saved in a notes app.

## ✅ Knowledge Check

1. What is the difference between screen state and persistent state?
2. Why does the example validate data in `from_dict()`?
3. Why is a dataclass useful for a note record?
4. What privacy risk appears when examples use real notes?
5. Why should GUI callbacks not own all data rules?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass field, default value, constructor calls
END

TASK 2
BEGIN
  CONSIDER: plain dictionary, JSON-friendly strings
END

TASK 3
BEGIN
  CONSIDER: get category, strip whitespace, fallback general
END

TASK 4
BEGIN
  CONSIDER: list comprehension, note.title, empty list
END

TASK 5
BEGIN
  CONSIDER: passwords, personal identifiers, medical details, unnecessary text
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: temporary widget values, saved records, load-time safety, structure, privacy, testability
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [TkDocs: Tk concepts](https://tkdocs.com/tutorial/concepts.html)

## 🧭 Takeaways

- Desktop apps need a clear boundary between screen values and durable data.
- State models should be ordinary Python objects before they become GUI features.
- Saved records should be validated on the way in and on the way back out.
- File-backed apps need privacy habits even when they stay local.
- This lesson prepares you to choose safe paths and write JSON storage.
