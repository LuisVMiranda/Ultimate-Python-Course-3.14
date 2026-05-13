import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class AppSettings:
    theme: str = "system"
    confirm_before_replace: bool = True


class SettingsError(ValueError):
    pass


def settings_from_mapping(data: dict[str, object]) -> AppSettings:
    theme = data.get("theme", "system")
    confirm = data.get("confirm_before_replace", True)
    if theme not in {"system", "light", "dark"}:
        raise SettingsError("Saved theme is not supported.")
    if not isinstance(confirm, bool):
        raise SettingsError("Saved confirmation setting must be true or false.")
    return AppSettings(theme=theme, confirm_before_replace=confirm)


def load_settings(path: Path) -> tuple[AppSettings, str]:
    if not path.exists():
        return AppSettings(), "Default settings loaded."
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return AppSettings(), "Settings file is invalid; defaults loaded."
    except OSError:
        return AppSettings(), "Settings could not be read; defaults loaded."

    if not isinstance(raw, dict):
        return AppSettings(), "Settings format is unsupported; defaults loaded."
    try:
        return settings_from_mapping(raw), "Saved settings loaded."
    except SettingsError as exc:
        return AppSettings(), f"{exc} Defaults loaded."


def save_settings(path: Path, settings: AppSettings) -> Path | None:
    path.parent.mkdir(parents=True, exist_ok=True)
    backup_path: Path | None = None
    if path.exists():
        backup_path = path.with_suffix(path.suffix + ".bak")
        backup_path.write_text(path.read_text(encoding="utf-8"), encoding="utf-8")

    payload = json.dumps(asdict(settings), indent=2, sort_keys=True)
    path.write_text(payload + "\n", encoding="utf-8")
    return backup_path


def demo() -> None:
    folder = Path(".generated-desktop-gui-month07")
    settings_path = folder / "settings.json"
    save_settings(settings_path, AppSettings(theme="dark"))
    loaded, status = load_settings(settings_path)
    print(status)
    print(loaded)
    backup = save_settings(settings_path, AppSettings(theme="light"))
    print(f"Backup created: {backup is not None}")


if __name__ == "__main__":
    demo()