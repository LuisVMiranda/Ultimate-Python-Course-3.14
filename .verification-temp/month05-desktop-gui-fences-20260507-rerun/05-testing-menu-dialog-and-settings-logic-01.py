import json
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class ToolSettings:
    default_mode: str = "Title Case"
    confirm_on_clear: bool = True

    def __post_init__(self) -> None:
        if self.default_mode not in {"Title Case", "Uppercase", "Lowercase"}:
            raise ValueError("Unknown default mode.")


class SettingsStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> ToolSettings:
        if not self.path.exists():
            return ToolSettings()
        raw_data = json.loads(self.path.read_text(encoding="utf-8"))
        return ToolSettings(
            default_mode=str(raw_data.get("default_mode", "Title Case")),
            confirm_on_clear=bool(raw_data.get("confirm_on_clear", True)),
        )

    def save(self, settings: ToolSettings) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")


class CommandRouter:
    def __init__(self) -> None:
        self._commands: dict[str, str] = {}

    def register(self, name: str, result: str) -> None:
        if not name.strip():
            raise ValueError("Command name is required.")
        self._commands[name] = result

    def run(self, name: str) -> str:
        if name not in self._commands:
            raise ValueError("Unknown command.")
        return self._commands[name]


def decide_clear_action(has_text: bool, confirm_on_clear: bool, user_answer: bool | None) -> str:
    if not has_text:
        return "nothing_to_clear"
    if not confirm_on_clear:
        return "clear"
    if user_answer is True:
        return "clear"
    return "cancel"


class DesktopLogicTests(unittest.TestCase):
    def test_router_runs_known_command(self) -> None:
        router = CommandRouter()
        router.register("save", "saved")
        self.assertEqual(router.run("save"), "saved")

    def test_router_rejects_unknown_command(self) -> None:
        with self.assertRaises(ValueError):
            CommandRouter().run("missing")

    def test_clear_policy_respects_cancel(self) -> None:
        self.assertEqual(decide_clear_action(True, True, None), "cancel")

    def test_settings_round_trip(self) -> None:
        path = Path(".generated-desktop-gui-month05-tests") / "settings.json"
        store = SettingsStore(path)
        store.save(ToolSettings(default_mode="Uppercase", confirm_on_clear=False))
        self.assertEqual(store.load(), ToolSettings(default_mode="Uppercase", confirm_on_clear=False))

    def test_invalid_settings_mode_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ToolSettings(default_mode="Mystery")


if __name__ == "__main__":
    unittest.main(verbosity=2)