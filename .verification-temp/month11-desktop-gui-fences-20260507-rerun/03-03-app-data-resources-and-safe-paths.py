from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
import tempfile


@dataclass(frozen=True)
class AppSettings:
    theme: str = "system"
    recent_file_name: str = ""


def app_data_dir(base_dir: Path, app_name: str) -> Path:
    cleaned = "".join(character for character in app_name.lower() if character.isalnum() or character == "-")
    if not cleaned:
        raise ValueError("App name must contain at least one safe character.")
    path = base_dir / cleaned
    path.mkdir(parents=True, exist_ok=True)
    return path


def settings_path(data_dir: Path) -> Path:
    return data_dir / "settings.json"


def save_settings(path: Path, settings: AppSettings) -> None:
    payload = {
        "theme": settings.theme,
        "recent_file_name": settings.recent_file_name,
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load_settings(path: Path) -> AppSettings:
    if not path.exists():
        return AppSettings()
    payload = json.loads(path.read_text(encoding="utf-8"))
    return AppSettings(
        theme=str(payload.get("theme", "system")),
        recent_file_name=Path(str(payload.get("recent_file_name", ""))).name,
    )


def main() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        data_dir = app_data_dir(base, "Desk Check")
        path = settings_path(data_dir)
        save_settings(path, AppSettings(theme="light", recent_file_name=r"C:\Private\plan.txt"))
        loaded = load_settings(path)
        print(f"Settings file: {path.name}")
        print(f"Recent file label: {loaded.recent_file_name}")


if __name__ == "__main__":
    main()