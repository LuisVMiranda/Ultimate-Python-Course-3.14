# 05 - Testing Menu, Dialog, and Settings Logic

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Identify which desktop behaviors can be tested without a window.
- Write tests for command routing.
- Write tests for dialog decision policy.
- Write tests for JSON settings round trips.
- Keep GUI tests deterministic by testing the model layer first.

## 🧠 Layman Explanation

Testing a desktop app does not mean every test must click buttons on a real screen. Much of the app is normal Python: command names, decision rules, file validation, settings loading, and text transformations.

If you test those parts first, manual GUI testing becomes smaller and more focused.

> Mental model: test the engine on the workbench before you test the dashboard.

## 🌍 Why This Matters

Automated GUI clicking can be useful later, but it is slower and more fragile than testing plain Python logic. Junior-friendly desktop projects should prove the behavior that matters before opening windows.

This is also a professional quality habit. Teams often separate UI shell code from application core logic so regression tests can run in CI, in headless environments, and on developer machines without display issues.

## 📚 Testable Boundaries

| Boundary | What To Test | No Window Needed? |
|---|---|---|
| Command router | Known commands run, unknown commands fail | Yes |
| Dialog policy | Yes, No, Cancel map to actions | Yes |
| Settings store | Defaults, validation, save/load | Yes |
| File policy | Extension, size, existence | Yes |
| Tkinter layout | Visual spacing and interaction | Usually manual at this stage |

## 💻 Code Example

Save this as `desktop_logic_tests.py`.

```python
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
```

These tests do not know about menus, buttons, or windows. They test the behavior those widgets will eventually call.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Only testing by clicking manually | Regressions are missed | Test pure logic with `unittest` |
| Opening windows in every test | Tests hang in headless environments | Keep model tests window-free |
| Mocking everything too early | Tests prove mocks, not behavior | Start with real small functions |
| Ignoring Cancel paths | Destructive bugs survive | Test cancel and no-change outcomes |
| Reusing real user settings in tests | Privacy and flakiness | Use generated local test files |

## 💡 Reminder

The easiest GUI test is the one you do not need because the underlying function is already tested.

## 🧼 Clean-Code Lens

- Keep command routing independent from Tkinter widgets.
- Keep dialog policies as pure functions.
- Keep settings stores small and explicit.
- Keep generated test files in visible project-local folders.
- Keep manual GUI checks focused on layout and interaction.

## 🧪 Practice Tasks

1. Add a test for duplicate command registration.
2. Add a test for `decide_clear_action(False, True, True)`.
3. Add a corrupted settings file test and choose the desired policy.
4. Add a file-extension validation function and test `.txt` vs `.exe`.
5. Write a manual checklist for the menu bar in the final capstone.

## ✅ Knowledge Check

1. Which parts of a desktop app are easiest to test without a window?
2. Why should Cancel paths be tested?
3. Why are generated local folders better than real user settings in tests?
4. What should manual GUI checks focus on after model tests pass?
5. Why can over-mocking make tests less useful?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: if name exists, ValueError, assertRaises
END

TASK 2
BEGIN
  CONSIDER: no text means no destructive action
END

TASK 3
BEGIN
  CONSIDER: fallback defaults or explicit error, choose intentionally
END

TASK 4
BEGIN
  CONSIDER: pathlib suffix, casefold, ValueError
END

TASK 5
BEGIN
  CONSIDER: File menu, Tools menu, shortcuts, clear confirmation, settings persistence
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: pure functions, destructive safety, privacy, layout and bindings, real behavior
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Desktop apps contain a lot of testable plain Python.
- Dialog decisions and settings policies should have tests.
- Avoid opening windows in automated beginner tests.
- Use generated local files instead of real user preferences.
- The final capstone combines menus, dialogs, settings, and tests.
