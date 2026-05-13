# 03 - Recoverable Loading, Saving, and Backups

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why saving is a data-protection responsibility.
- Load JSON settings with safe defaults.
- Detect invalid or corrupted saved data.
- Write a backup before replacing important local content.
- Keep recovery behavior understandable to the user.

## 🧠 Layman Explanation

Saving data is like updating a notebook. A careful person checks that the notebook is the right one, copies the old page if it matters, writes the new page clearly, and knows what to do if the pen fails halfway through.

A desktop app should be just as careful. It should not destroy the only copy of a user's local work because one save operation failed.

> Mental model: recovery is planned before the save button is wired.

## 🌍 Why This Matters

Desktop apps often keep local settings, recent files, notes, drafts, exports, and generated reports. Users expect those files to survive mistakes and interruptions. Even beginner projects should model non-destructive habits: validate before trust, preserve previous data when reasonable, and explain what happened.

This lesson uses workspace-local fictional files only. It avoids real personal documents and hidden system app-data folders.

## 📚 Concept Walkthrough

| Concern | Safe Habit | User Benefit |
|---|---|---|
| Missing settings | Load defaults | App still opens |
| Invalid JSON | Report the problem and use defaults | User can recover |
| Unsupported schema | Validate fields before trust | Avoid strange behavior |
| Existing output | Create a backup or write a new file | Prevent data loss |
| Save failure | Keep old file untouched when possible | Safer retry |

## 💻 Code Example: Settings Recovery And Backup Write

This example creates a fictional settings file, loads it safely, and writes a backup before saving new content.

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Trusting JSON because it parsed | Parsed data can still have wrong fields | Validate the schema you expect |
| Overwriting without a backup | User loses the previous good version | Preserve old content when replacing |
| Storing real secrets in settings examples | Teaches unsafe habits | Use harmless preferences only |
| Hiding corrupt settings silently | User cannot fix repeated problems | Show a calm recovery status |
| Saving from deep widget code | Hard to test and recover | Keep persistence in a separate function |

## 💡 Reminder

Parsing is not validation. A file can be valid JSON and still be invalid for your app.

## 🧼 Clean-Code Lens

- Represent settings with a dataclass.
- Validate loaded mappings before creating app state.
- Keep defaults explicit and boring.
- Make backups before replacement when data matters.
- Return status text that the GUI can show without knowing file internals.

## 🧪 Practice Tasks

1. Add a `font_size` setting with a safe range.
2. Add a backup timestamp field inside the saved JSON.
3. Make `load_settings()` return a warning severity along with status.
4. Write a short recovery plan for a corrupted settings file.
5. Explain why settings examples should not include passwords or tokens.

## ✅ Knowledge Check

1. Why should an app load defaults when settings are missing?
2. What is the difference between JSON parsing and schema validation?
3. Why create a backup before replacing a file?
4. What should a user-facing message say when settings are corrupt?
5. Why should persistence logic be separate from widgets?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: integer check, min and max, default fallback
END

TASK 2
BEGIN
  CONSIDER: metadata field, ISO-like string, no sensitive data
END

TASK 3
BEGIN
  CONSIDER: tuple or dataclass, info/warning/error, GUI display
END

TASK 4
BEGIN
  CONSIDER: keep backup, load defaults, tell user where to retry
END

TASK 5
BEGIN
  CONSIDER: local privacy, accidental commits, secret rotation
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: availability, validation, data protection, calm recovery, separation
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 built-in exceptions documentation](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Saving code should protect existing user data.
- Defaults help apps recover from missing or invalid settings.
- Valid JSON still needs app-specific validation.
- Backups make replacement safer and easier to explain.
- Recovery behavior should be testable outside the GUI.
