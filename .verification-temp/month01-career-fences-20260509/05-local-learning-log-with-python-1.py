from pathlib import Path
import json


REQUIRED_FIELDS = ("date", "topic", "evidence", "next_action")
PRIVATE_MARKERS = ("secret", "password", "token", "customer", "address")


def validate_entry(entry: dict[str, str]) -> list[str]:
    problems: list[str] = []
    for field in REQUIRED_FIELDS:
        if not entry.get(field, "").strip():
            problems.append(f"missing {field}")
    combined_text = " ".join(entry.values()).lower()
    for marker in PRIVATE_MARKERS:
        if marker in combined_text:
            problems.append(f"private marker found: {marker}")
    return problems


def save_entries(path: Path, entries: list[dict[str, str]]) -> None:
    all_problems = [validate_entry(entry) for entry in entries]
    if any(all_problems):
        raise ValueError(f"Cannot save invalid learning entries: {all_problems}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(entries, indent=2), encoding="utf-8")


entries = [
    {
        "date": "2026-05-09",
        "topic": "Git staging",
        "evidence": "Practiced reviewing status before staging README changes",
        "next_action": "Write a clearer commit message for the next change",
    }
]

save_entries(Path("generated/month01-career-learning-log/entries.json"), entries)
print("Saved validated local learning entries.")