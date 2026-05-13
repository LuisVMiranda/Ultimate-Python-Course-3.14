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