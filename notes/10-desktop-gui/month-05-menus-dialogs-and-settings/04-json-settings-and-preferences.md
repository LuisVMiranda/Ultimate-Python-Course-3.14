# 04 - JSON Settings and Preferences

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what desktop app settings are.
- Store small preferences in a JSON file.
- Load defaults when settings are missing or broken.
- Validate preferences before using them.
- Save settings without hiding file behavior inside widgets.

## 🧠 Layman Explanation

Settings are the app's memory for user preferences. They answer questions like: Which mode should open first? Should the app ask before clearing text? What file did the user last open?

For small beginner apps, a local JSON file is enough. It is readable, portable, and easy to validate. The important habit is to treat the settings file as input, not as guaranteed truth.

> Mental model: settings are preferences, not proof; load them carefully and keep useful defaults.

## 🌍 Why This Matters

Professional desktop tools feel better when they remember sensible preferences. A technician should not need to choose the same default mode every time. A data-entry worker should not need to resize the same window repeatedly.

Settings can also create privacy and stability risks. Storing recent files may reveal sensitive paths. Broken JSON should not crash the whole app. Secrets should not be placed in plain settings files.

## 📚 Concept Walkthrough

| Setting | Example | Risk | Safer Habit |
|---|---|---|---|
| Display preference | Default text action | Invalid value | Validate against allowed choices |
| Safety preference | Confirm before clear | User disables protection | Use clear labels and safe defaults |
| Recent file | Last opened path | Reveals local private path | Store only when useful and explain the tradeoff |
| Window state | Size or layout | Bad value breaks UI | Clamp or ignore invalid values |
| Secrets | API token | Plain-text leak | Do not store secrets in beginner JSON settings |

## 💻 Code Example

Save this as `json_settings_demo.py`.

```python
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
```

The store returns defaults if the file is missing or unreadable. That is a user-friendly choice for preferences. For critical business records, silently falling back may be wrong; the app should report the problem more strongly.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Trusting every JSON value | Invalid settings break the UI | Validate allowed choices |
| Storing passwords in settings JSON | Secret leak | Use proper credential storage later |
| Crashing on broken preferences | App becomes unusable | Fall back to defaults for noncritical settings |
| Saving inside every widget callback | File writes become scattered | Use a settings store |
| Hiding recent file behavior | Privacy surprise | Make recent-file storage intentional |

## 💡 Reminder

Settings should make the app easier to use, not harder to recover when a preference file breaks.

## 🧼 Clean-Code Lens

- Keep a dataclass for the settings shape.
- Keep load and save behavior inside one store object.
- Keep defaults explicit.
- Keep invalid values from reaching widgets.
- Keep secrets out of beginner settings files.

## 🧪 Practice Tasks

1. Add a `font_size` setting and clamp it between 10 and 24.
2. Add a `remember_recent_file` setting that defaults to `False`.
3. Write a broken JSON file and confirm the app loads defaults.
4. Add a function that explains whether settings were loaded or reset.
5. Explain why preferences and user records need different error policies.

## ✅ Knowledge Check

1. Why should settings be validated after loading?
2. Why is JSON acceptable for small preferences?
3. Why should secrets not be stored in this settings file?
4. What does the temporary file plus `replace()` save pattern improve?
5. When might falling back to defaults be the wrong behavior?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: int conversion, min, max, settings model validation
END

TASK 2
BEGIN
  CONSIDER: boolean field, save recent_file only when enabled
END

TASK 3
BEGIN
  CONSIDER: write invalid text, load, defaults
END

TASK 4
BEGIN
  CONSIDER: status message, loaded, missing, reset
END

TASK 5
BEGIN
  CONSIDER: preferences recoverable, records may be business-critical
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: untrusted file, readable simple data, secret leakage, safer overwrite, critical data
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Settings are local preferences that need defaults and validation.
- JSON is a practical first format for small desktop preferences.
- Broken settings should not make a beginner app unusable.
- Recent-file paths can be privacy-sensitive.
- The next lesson tests menus, dialog policies, and settings without opening a window.
