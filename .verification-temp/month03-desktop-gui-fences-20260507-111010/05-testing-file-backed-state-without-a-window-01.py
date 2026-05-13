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