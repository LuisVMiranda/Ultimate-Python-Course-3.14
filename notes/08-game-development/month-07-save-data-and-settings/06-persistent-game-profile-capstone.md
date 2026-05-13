# Persistent Game Profile Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small persistent profile module.
- Save progress and settings as validated JSON.
- Recover from missing or corrupt profile files.
- Keep persistence code separate from gameplay decisions.

## 🧠 Layman Explanation

This capstone gives your game a careful memory. It remembers progress and settings, but it checks that memory before trusting it.

> Key mental model: persistence is a service your game calls at important moments, not something the frame loop does constantly.

## 🌍 Why This Matters

This is the first game-development month where the player can close the program and come back later. The same habits apply to desktop apps, editors, launchers, and tools: validate local files, write safely, keep privacy minimal, and test recovery.

## 📚 Concept Walkthrough

| Component | Responsibility | What It Avoids |
|---|---|---|
| `GameSettings` | Player preferences | Scattered setting globals |
| `GameProfile` | Durable progress | Saving temporary runtime state |
| `ProfileStore` | Filesystem boundary | Path confusion and direct writes |
| Tests | Recovery confidence | Startup crashes and data loss |

## 💻 Code Example

```python
import argparse
import json
import unittest
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from uuid import uuid4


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


def workspace_test_root(label: str) -> Path:
    root = Path(".example-temp") / f"{label}-{uuid4().hex}"
    root.mkdir(parents=True, exist_ok=True)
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
        profile, warning = ProfileStore(workspace_test_root("missing-profile")).load()
        self.assertEqual(profile, default_profile())
        self.assertIsNotNone(warning)

    def test_saved_profile_loads(self) -> None:
        store = ProfileStore(workspace_test_root("saved-profile"))
        store.save(record_level_result(default_profile(), 2, 500))
        profile, warning = store.load()
        self.assertEqual(profile.best_score, 500)
        self.assertIsNone(warning)

    def test_corrupt_profile_recovers(self) -> None:
        store = ProfileStore(workspace_test_root("corrupt-profile"))
        store.profile_root.mkdir(parents=True, exist_ok=True)
        store.profile_path.write_text("{broken", encoding="utf-8")
        profile, warning = store.load()
        self.assertEqual(profile.highest_level_unlocked, 1)
        self.assertIn("safe defaults", warning or "")


def demo() -> None:
    store = ProfileStore(workspace_test_root("profile-demo") / "local-profile")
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
    parser.add_argument("--demo", action="store_true", help="run a local throwaway profile demo")
    args = parser.parse_args()
    if args.demo:
        demo()
    else:
        unittest.main(argv=["persistent-profile-tests"], exit=False)
```

Run the tests first. Use the demo mode only when you want to see a throwaway save/load flow.

## ⚠️ Common Mistakes

- Letting gameplay functions read and write files directly.
- Saving progress before validating score and level numbers.
- Treating corrupt files as impossible.
- Writing save files every frame instead of at level completion or settings changes.
- Saving personal data that the game does not need.

## 💡 Reminder

Your game should survive first launch, normal launch, and damaged save launch.

## 🧼 Clean-Code Lens

- Keep `ProfileStore` responsible for files.
- Keep profile parsing responsible for validation.
- Keep gameplay functions responsible for game rules.
- Keep tests responsible for missing, valid, and corrupt cases.

## 🧪 Practice Tasks

1. Add a `last_completed_level` field with validation.
2. Add a `difficulty` setting with allowed values.
3. Add a test for a profile where `settings` is missing.
4. Change the save policy so progress saves only after level completion.
5. Write a player-facing recovery message that avoids local path details.

## ✅ Knowledge Check

1. Why does the capstone keep `ProfileStore` separate from gameplay rules?
2. What does the corrupt-profile test prove?
3. Why should `record_level_result` validate both level and score?
4. Why does the demo use an isolated workspace-local folder?
5. When should a real game save this profile?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: int range, default, asdict, parse_profile
END

TASK 2
BEGIN
  CONSIDER: allowed set, GameSettings, parse_settings
END

TASK 3
BEGIN
  CONSIDER: missing key, ValueError, recovery warning, default profile
END

TASK 4
BEGIN
  CONSIDER: event boundary, no render-loop writes, explicit save call
END

TASK 5
BEGIN
  CONSIDER: plain language, safe default, no absolute path, next action
END
```

## 🔗 Resources

- [Official Python documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python documentation: argparse](https://docs.python.org/3.14/library/argparse.html)

## 🧭 Takeaways

- Persistence should be isolated from gameplay logic.
- Loaded profile data needs validation before use.
- Missing and corrupt saves should recover calmly.
- Save on meaningful events, not every frame.
