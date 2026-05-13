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