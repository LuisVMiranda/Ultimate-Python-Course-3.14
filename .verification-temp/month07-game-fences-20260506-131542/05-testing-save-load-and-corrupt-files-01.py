import json
import unittest
from dataclasses import dataclass, asdict
from pathlib import Path
from tempfile import TemporaryDirectory


@dataclass(frozen=True)
class Profile:
    schema_version: int = 1
    best_score: int = 0
    highest_level_unlocked: int = 1


def default_profile() -> Profile:
    return Profile()


def workspace_temp_root() -> Path:
    root = Path(".example-temp")
    root.mkdir(exist_ok=True)
    return root


def parse_profile(text: str) -> Profile:
    raw = json.loads(text)
    if not isinstance(raw, dict):
        raise ValueError("Profile must be a JSON object.")
    best_score = raw.get("best_score")
    highest_level_unlocked = raw.get("highest_level_unlocked")
    if not isinstance(best_score, int) or isinstance(best_score, bool) or best_score < 0:
        raise ValueError("Invalid best_score.")
    if not isinstance(highest_level_unlocked, int) or highest_level_unlocked < 1:
        raise ValueError("Invalid highest_level_unlocked.")
    return Profile(1, best_score, highest_level_unlocked)


def load_profile(path: Path) -> tuple[Profile, str | None]:
    if not path.exists():
        return default_profile(), "No save found; started a new profile."
    try:
        return parse_profile(path.read_text(encoding="utf-8")), None
    except (OSError, json.JSONDecodeError, ValueError):
        return default_profile(), "Save could not be loaded; started a safe default profile."


class SaveLoadTests(unittest.TestCase):
    def test_missing_file_returns_default_profile(self) -> None:
        with TemporaryDirectory(dir=workspace_temp_root()) as folder:
            profile, warning = load_profile(Path(folder) / "profile.json")
        self.assertEqual(profile, default_profile())
        self.assertIsNotNone(warning)

    def test_valid_file_loads_profile(self) -> None:
        with TemporaryDirectory(dir=workspace_temp_root()) as folder:
            path = Path(folder) / "profile.json"
            path.write_text(json.dumps(asdict(Profile(best_score=99))), encoding="utf-8")
            profile, warning = load_profile(path)
        self.assertEqual(profile.best_score, 99)
        self.assertIsNone(warning)

    def test_corrupt_file_returns_default_profile(self) -> None:
        with TemporaryDirectory(dir=workspace_temp_root()) as folder:
            path = Path(folder) / "profile.json"
            path.write_text("{not valid json", encoding="utf-8")
            profile, warning = load_profile(path)
        self.assertEqual(profile.best_score, 0)
        self.assertIn("safe default", warning or "")


if __name__ == "__main__":
    unittest.main()
