import json
from dataclasses import asdict, dataclass
from pathlib import Path


ALLOWED_MODES = {"Title Case", "Uppercase", "Lowercase"}


@dataclass(frozen=True)
class ToolSettings:
    default_mode: str = "Title Case"
    confirm_on_clear: bool = True
    recent_file: str | None = None

    def __post_init__(self) -> None:
        if self.default_mode not in ALLOWED_MODES:
            raise ValueError("Unknown default mode.")
        if self.recent_file is not None and not self.recent_file.strip():
            raise ValueError("Recent file cannot be blank.")


class SettingsStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> ToolSettings:
        if not self.path.exists():
            return ToolSettings()
        try:
            raw_data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(raw_data, dict):
                raise ValueError("Settings should be a JSON object.")
            return ToolSettings(
                default_mode=str(raw_data.get("default_mode", "Title Case")),
                confirm_on_clear=bool(raw_data.get("confirm_on_clear", True)),
                recent_file=raw_data.get("recent_file"),
            )
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            return ToolSettings()

    def save(self, settings: ToolSettings) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.path.with_suffix(".tmp")
        temp_path.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
        temp_path.replace(self.path)


def main() -> None:
    store = SettingsStore(Path(".generated-desktop-gui-month05") / "settings.json")
    settings = ToolSettings(default_mode="Uppercase", recent_file="sample.txt")
    store.save(settings)
    loaded = store.load()
    print(f"Default mode: {loaded.default_mode}")
    print(f"Confirm clear: {loaded.confirm_on_clear}")


if __name__ == "__main__":
    main()