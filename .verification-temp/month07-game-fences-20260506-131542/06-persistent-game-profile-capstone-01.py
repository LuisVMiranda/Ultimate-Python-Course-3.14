import argparse
import json
import unittest
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from tempfile import TemporaryDirectory


CURRENT_SCHEMA_VERSION = 1
ALLOWED_COLOR_MODES = {"normal", "high_contrast", "mono"}


@dataclass(frozen=True)
class GameSettings:
    muted: bool = False
    volume: int = 7
    color_mode: str = "normal"


@dataclass(frozen=True)
class GameProfile:
    schema_version: int = CURRENT_SCHEMA_VERSION
    display_name: str = "Player"
    highest_level_unlocked: int = 1
    best_score: int = 0
    settings: GameSettings = GameSettings()


def default_profile() -> GameProfile:
    return GameProfile()


def workspace_temp_root() -> Path:
    root = Path(".example-temp")
    root.mkdir(exist_ok=True)
    return root


def require_int(data: dict[str, object], key: str, minimum: int, maximum: int) -> int:
    value = data.get(key)
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{key} must be an integer.")
    if value < minimum or value > maximum:
        raise ValueError(f"{key} is outside the allowed range.")
    return value


def parse_settings(raw: object) -> GameSettings:
    if not isinstance(raw, dict):
        raise ValueError("settings must be an object.")
    muted = raw.get("muted")
    color_mode = raw.get("color_mode")
    if not isinstance(muted, bool):
        raise ValueError("muted must be true or false.")
    if not isinstance(color_mode, str) or color_mode not in ALLOWED_COLOR_MODES:
        raise ValueError("color_mode is not supported.")
    return GameSettings(
        muted=muted,
        volume=require_int(raw, "volume", 0, 10),
        color_mode=color_mode,
    )


def parse_profile(text: str) -> GameProfile:
    raw = json.loads(text)
    if not isinstance(raw, dict):
        raise ValueError("profile must be a JSON object.")
    schema_version = require_int(raw, "schema_version", 1, CURRENT_SCHEMA_VERSION)
    display_name = raw.get("display_name")
    if not isinstance(display_name, str) or not display_name.strip():
        raise ValueError("display_name must be non-empty text.")
    if len(display_name) > 24:
        raise ValueError("display_name is too long.")
    return GameProfile(
        schema_version=schema_version,
        display_name=display_name.strip(),
        highest_level_unlocked=require_int(raw, "highest_level_unlocked", 1, 12),
        best_score=require_int(raw, "best_score", 0, 999_999),
        settings=parse_settings(raw.get("settings")),
    )


class ProfileStore:
    def __init__(self, profile_root: Path) -> None:
        self.profile_root = profile_root
        self.profile_path = self._resolve_inside("profile.json")

    def _resolve_inside(self, relative_name: str) -> Path:
        root = self.profile_root.resolve()
        path = (root / relative_name).resolve()
        if root != path and root not in path.parents:
            raise ValueError("profile path escapes the allowed folder.")
        return path

    def load(self) -> tuple[GameProfile, str | None]:
        if not self.profile_path.exists():
            return default_profile(), "No profile found; started a new one."
        try:
            return parse_profile(self.profile_path.read_text(encoding="utf-8")), None
        except (OSError, json.JSONDecodeError, ValueError):
            return default_profile(), "Profile could not be loaded; safe defaults were used."

    def save(self, profile: GameProfile) -> None:
        self.profile_root.mkdir(parents=True, exist_ok=True)
        temporary_path = self.profile_path.with_suffix(".json.tmp")
        temporary_path.write_text(
            json.dumps(asdict(profile), indent=2, sort_keys=True),
            encoding="utf-8",
        )
        temporary_path.replace(self.profile_path)


def record_level_result(profile: GameProfile, level_number: int, score: int) -> GameProfile:
    if level_number < 1 or level_number > 12:
        raise ValueError("level_number is outside the campaign range.")
    if score < 0:
        raise ValueError("score cannot be negative.")
    return replace(
        profile,
        highest_level_unlocked=max(profile.highest_level_unlocked, level_number + 1),
        best_score=max(profile.best_score, score),
    )


class PersistentProfileTests(unittest.TestCase):
    def test_missing_profile_uses_default(self) -> None:
        with TemporaryDirectory(dir=workspace_temp_root()) as folder:
            profile, warning = ProfileStore(Path(folder)).load()
        self.assertEqual(profile, default_profile())
        self.assertIsNotNone(warning)

    def test_saved_profile_loads(self) -> None:
        with TemporaryDirectory(dir=workspace_temp_root()) as folder:
            store = ProfileStore(Path(folder))
            store.save(record_level_result(default_profile(), 2, 500))
            profile, warning = store.load()
        self.assertEqual(profile.best_score, 500)
        self.assertIsNone(warning)

    def test_corrupt_profile_recovers(self) -> None:
        with TemporaryDirectory(dir=workspace_temp_root()) as folder:
            store = ProfileStore(Path(folder))
            store.profile_root.mkdir(parents=True, exist_ok=True)
            store.profile_path.write_text("{broken", encoding="utf-8")
            profile, warning = store.load()
        self.assertEqual(profile.highest_level_unlocked, 1)
        self.assertIn("safe defaults", warning or "")


def demo() -> None:
    with TemporaryDirectory(dir=workspace_temp_root()) as folder:
        store = ProfileStore(Path(folder) / "local-profile")
        profile, warning = store.load()
        if warning:
            print(warning)
        profile = record_level_result(profile, level_number=1, score=350)
        profile = replace(profile, settings=replace(profile.settings, muted=True))
        store.save(profile)
        loaded, _ = store.load()
        print(f"{loaded.display_name}: best score {loaded.best_score}, muted={loaded.settings.muted}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="run a local temporary profile demo")
    args = parser.parse_args()
    if args.demo:
        demo()
    else:
        unittest.main(argv=["persistent-profile-tests"], exit=False)
