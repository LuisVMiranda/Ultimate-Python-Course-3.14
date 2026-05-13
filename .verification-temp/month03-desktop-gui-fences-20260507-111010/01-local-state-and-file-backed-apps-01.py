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