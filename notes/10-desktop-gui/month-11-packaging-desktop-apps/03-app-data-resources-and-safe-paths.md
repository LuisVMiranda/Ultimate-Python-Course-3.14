# App Data, Resources, and Safe Paths

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between bundled resources and user data.
- Avoid relying on the current working directory in packaged apps.
- Choose explicit local app-data paths for practice utilities.
- Keep file-path behavior testable and privacy-aware.

## 🧠 Layman Explanation

A desktop app has two kinds of files. Some files come with the app, like icons, templates, sample data, and help text. Other files are created by the user, like settings, notes, exports, and local databases.

Those files should not be mixed together. Bundled resources belong with the package. User data belongs in a location chosen by the app or the user, not inside the source tree.

> Key mental model: resources are shipped with the app; data is created by the user and must be protected.

## 🌍 Why This Matters

Packaged apps often run from locations that are not your project folder. A shortcut may launch from a different current working directory. A zipapp may read code from an archive. A frozen app may unpack resources in a tool-specific place.

If your code assumes `Path("settings.json")`, it may work during development and fail after installation. Worse, it may write private data into the wrong folder.

| File Type | Example | Safer Handling |
|---|---|---|
| Bundled resource | Default checklist template | Package resource or explicit install path |
| User setting | Window size, recent file list | App-data folder |
| User content | Notes, tickets, exports | User-selected path or app-data folder |
| Build artifact | Wheel, zipapp, release folder | `dist/` or generated release folder |
| Test fixture | Fake database, sample config | Temporary or workspace-local verification folder |

## 📚 Concept Walkthrough

Python's `importlib.resources` supports reading files that are part of a package. For beginner desktop work, it is enough to learn the rule: packaged resources should be accessed through package-aware APIs or through explicit paths passed to the app.

For user data, this course uses explicit workspace-local generated folders in examples. Real apps may choose platform-specific app-data directories, but the professional idea is the same: do not silently write beside package source.

| Path Habit | Risk | Better Habit |
|---|---|---|
| `open("config.json")` | Depends on launch folder | Pass a `Path` into the app |
| `Path(__file__).parent / "data"` | Can break in some package modes | Use package resources for bundled data |
| Saving in source tree | Pollutes releases and Git | Use app-data or user-selected paths |
| Displaying full private paths | Privacy leak in screenshots | Show friendly names when possible |

## 💻 Code Example

This example creates a safe practice app-data folder and writes settings there. It stays local, explicit, and easy to clean up.

```python
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
import tempfile


@dataclass(frozen=True)
class AppSettings:
    theme: str = "system"
    recent_file_name: str = ""


def app_data_dir(base_dir: Path, app_name: str) -> Path:
    cleaned = "".join(character for character in app_name.lower() if character.isalnum() or character == "-")
    if not cleaned:
        raise ValueError("App name must contain at least one safe character.")
    path = base_dir / cleaned
    path.mkdir(parents=True, exist_ok=True)
    return path


def settings_path(data_dir: Path) -> Path:
    return data_dir / "settings.json"


def save_settings(path: Path, settings: AppSettings) -> None:
    payload = {
        "theme": settings.theme,
        "recent_file_name": settings.recent_file_name,
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load_settings(path: Path) -> AppSettings:
    if not path.exists():
        return AppSettings()
    payload = json.loads(path.read_text(encoding="utf-8"))
    return AppSettings(
        theme=str(payload.get("theme", "system")),
        recent_file_name=Path(str(payload.get("recent_file_name", ""))).name,
    )


def main() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        data_dir = app_data_dir(base, "Desk Check")
        path = settings_path(data_dir)
        save_settings(path, AppSettings(theme="light", recent_file_name=r"C:\Private\plan.txt"))
        loaded = load_settings(path)
        print(f"Settings file: {path.name}")
        print(f"Recent file label: {loaded.recent_file_name}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Assuming the current working directory is the project root.
- Writing user settings inside the installed package folder.
- Bundling real local databases, logs, or screenshots into release artifacts.
- Showing full local paths in status messages, screenshots, or demo output.
- Treating hidden folders as automatically secure.

## 💡 Reminder

Packaged desktop apps should know which files are shipped resources and which files are private user data.

## 🧼 Clean-Code Lens

- Pass paths into functions instead of hiding them in globals.
- Store only the data you need.
- Normalize display labels so private parent folders do not leak.
- Keep file-writing code small and easy to test.
- Document which generated folders are safe to delete.

## 🧪 Practice Tasks

1. Add a `window_size` field to `AppSettings` and validate that it is a pair of positive integers.
2. Write a function that returns a user-friendly label for a chosen file without exposing the full path.
3. List three files that belong in a package and three files that should stay out of a package.
4. Explain how this lesson's explicit app-data folder would change in a real cross-platform app.

## ✅ Knowledge Check

1. What is the difference between a bundled resource and user data?
2. Why can `Path("settings.json")` fail after packaging?
3. Why should a recent-file display often show only the file name?
4. What is the benefit of passing `base_dir` into `app_data_dir()`?
5. Why is a hidden folder not the same as secure storage?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  ADD: width, height
  VALIDATE: integers greater than zero
  DEFAULT: sensible size
END

TASK 2
BEGIN
  INPUT: Path
  RETURN: path.name or friendly placeholder
  AVOID: parent folders
END

TASK 3
BEGIN
  PACKAGE: icons, templates, help text
  EXCLUDE: logs, real databases, personal screenshots
END

TASK 4
BEGIN
  CONSIDER: platform conventions, permissions, backups, user choice
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: shipped vs created, launch directory, privacy, testable dependency, obscurity not security
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: importlib.resources](https://docs.python.org/3.14/library/importlib.resources.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python Packaging User Guide: Including files in source distributions with MANIFEST.in](https://packaging.python.org/en/latest/guides/using-manifest-in/)

## 🧭 Takeaways

- Resources and user data have different jobs.
- Current-directory assumptions break packaged apps.
- Explicit paths make file behavior testable.
- Privacy matters even in small local utilities.
