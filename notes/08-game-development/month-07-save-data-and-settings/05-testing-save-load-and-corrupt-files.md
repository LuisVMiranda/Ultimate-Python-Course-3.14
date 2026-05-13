# Testing Save, Load, And Corrupt Files

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test missing, valid, and corrupt save files.
- Use isolated throwaway directories for filesystem tests.
- Keep tests deterministic and local.
- Verify recovery behavior without deleting unrelated files.

## 🧠 Layman Explanation

Save/load tests are practice emergencies. You intentionally give the game a missing file, a good file, and a broken file so you can see whether it recovers calmly.

> Key mental model: a save system is not done until the failure paths are tested.

## 🌍 Why This Matters

Players can lose trust quickly when progress disappears or a game crashes on startup. Professional save systems are tested against realistic damage: missing files, invalid JSON, wrong types, and old formats.

## 📚 Concept Walkthrough

| Test Case | What It Proves | Expected Behavior |
|---|---|---|
| Missing file | First launch works | Return default profile |
| Valid file | Normal progress loads | Return saved profile |
| Corrupt JSON | Startup does not crash | Return default plus warning |
| Wrong schema | Bad data is rejected | Return default plus warning |

## 💻 Code Example

```python
import json
import unittest
from dataclasses import dataclass, asdict
from pathlib import Path
from uuid import uuid4


@dataclass(frozen=True)
class Profile:
    schema_version: int = 1
    best_score: int = 0
    highest_level_unlocked: int = 1


def default_profile() -> Profile:
    return Profile()


def workspace_test_root(label: str) -> Path:
    root = Path(".example-temp") / f"{label}-{uuid4().hex}"
    root.mkdir(parents=True, exist_ok=True)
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
        folder = workspace_test_root("missing-profile")
        profile, warning = load_profile(folder / "profile.json")
        self.assertEqual(profile, default_profile())
        self.assertIsNotNone(warning)

    def test_valid_file_loads_profile(self) -> None:
        folder = workspace_test_root("valid-profile")
        path = folder / "profile.json"
        path.write_text(json.dumps(asdict(Profile(best_score=99))), encoding="utf-8")
        profile, warning = load_profile(path)
        self.assertEqual(profile.best_score, 99)
        self.assertIsNone(warning)

    def test_corrupt_file_returns_default_profile(self) -> None:
        folder = workspace_test_root("corrupt-profile")
        path = folder / "profile.json"
        path.write_text("{not valid json", encoding="utf-8")
        profile, warning = load_profile(path)
        self.assertEqual(profile.best_score, 0)
        self.assertIn("safe default", warning or "")


if __name__ == "__main__":
    unittest.main()
```

These tests use workspace-local throwaway directories so they never touch a real player profile.

## ⚠️ Common Mistakes

- Testing only the happy path.
- Reusing a real save folder during tests.
- Letting corrupt-file tests print noisy tracebacks to players.
- Deleting parent directories during cleanup without checking boundaries.

## 💡 Reminder

Test recovery behavior before players need it.

## 🧼 Clean-Code Lens

- Make parsing separate from file reading.
- Return warnings that the UI can display politely.
- Use workspace-local throwaway directories for tests.
- Keep tests small: one failure mode per test.

## 🧪 Practice Tasks

1. Add a test for a negative `best_score`.
2. Add a test for a JSON list instead of a JSON object.
3. Add a warning message for an unsupported schema version.
4. Explain why tests should avoid real player save folders.

## ✅ Knowledge Check

1. What does a missing-file test prove?
2. Why should corrupt JSON return a controlled recovery path?
3. Why are isolated throwaway directories useful in tests?
4. Why should parsing and file reading be separate functions?
5. What should a test do when a loaded value has the wrong type?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: write JSON, best_score -1, load, expect default and warning
END

TASK 2
BEGIN
  CONSIDER: JSON array, parse_profile, ValueError, recovery path
END

TASK 3
BEGIN
  CONSIDER: schema_version, old version, future migration, safe default
END

TASK 4
BEGIN
  CONSIDER: isolation, no data loss, repeatable tests, cleanup safety
END
```

## 🔗 Resources

- [Official Python documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python documentation: json exceptions](https://docs.python.org/3.14/library/json.html#exceptions)

## 🧭 Takeaways

- Save systems need tests for failure paths.
- Throwaway directories keep filesystem tests isolated.
- Recovery behavior is part of the user experience.
