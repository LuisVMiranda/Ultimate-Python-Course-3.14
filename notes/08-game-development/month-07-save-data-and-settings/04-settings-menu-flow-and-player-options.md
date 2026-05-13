# Settings Menu Flow And Player Options

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Model settings as validated data.
- Apply setting changes through explicit commands.
- Keep display settings separate from gameplay rules.
- Save settings only after accepted changes.

## 🧠 Layman Explanation

A settings menu is a control panel. The player flips switches, and the game checks whether each switch position is allowed before remembering it.

> Key mental model: a setting is a promise the game must understand every time it starts.

## 🌍 Why This Matters

Settings affect accessibility, comfort, and player trust. Volume, color mode, text speed, and difficulty should be predictable. If settings are loose strings everywhere, typos and invalid values can break menus or make the game feel inconsistent.

## 📚 Concept Walkthrough

| Setting | Type | Validation Rule |
|---|---|---|
| `muted` | Boolean | Must be `True` or `False` |
| `volume` | Integer | 0 through 10 |
| `color_mode` | Text choice | `normal`, `high_contrast`, or `mono` |
| `text_speed` | Integer | 1 through 5 |

## 💻 Code Example

```python
from dataclasses import dataclass, replace


ALLOWED_COLOR_MODES = {"normal", "high_contrast", "mono"}


@dataclass(frozen=True)
class GameSettings:
    muted: bool = False
    volume: int = 7
    color_mode: str = "normal"
    text_speed: int = 3


def validate_settings(settings: GameSettings) -> GameSettings:
    if settings.volume < 0 or settings.volume > 10:
        raise ValueError("volume must be from 0 through 10.")
    if settings.color_mode not in ALLOWED_COLOR_MODES:
        raise ValueError("color_mode is not supported.")
    if settings.text_speed < 1 or settings.text_speed > 5:
        raise ValueError("text_speed must be from 1 through 5.")
    return settings


def apply_settings_command(settings: GameSettings, command: str) -> GameSettings:
    command = command.strip().lower()
    if command == "mute":
        return replace(settings, muted=True)
    if command == "unmute":
        return replace(settings, muted=False)
    if command == "volume up":
        return replace(settings, volume=min(10, settings.volume + 1))
    if command == "volume down":
        return replace(settings, volume=max(0, settings.volume - 1))
    if command.startswith("color "):
        return validate_settings(replace(settings, color_mode=command.removeprefix("color ")))
    raise ValueError("Unknown settings command.")


if __name__ == "__main__":
    settings = GameSettings()
    for command in ["volume up", "mute", "color high_contrast"]:
        settings = validate_settings(apply_settings_command(settings, command))
    print(settings)
```

The command handler returns new settings. Another layer can decide when to save them to disk.

## ⚠️ Common Mistakes

- Letting settings code directly control unrelated gameplay state.
- Saving a setting before checking whether it is valid.
- Treating every text command as a valid preference.
- Forgetting accessibility settings such as high contrast or text speed.

## 💡 Reminder

Settings should be boring, predictable, and easy to validate.

## 🧼 Clean-Code Lens

- Use a small data model for settings.
- Keep allowed choices in one place.
- Return updated settings instead of mutating hidden globals.
- Save settings after accepted menu actions, not inside the render loop.

## 🧪 Practice Tasks

1. Add a `difficulty` setting with three allowed values.
2. Add a command that increases `text_speed`.
3. Decide which settings should affect rendering and which should affect rules.
4. Write a recovery message for an invalid settings file.

## ✅ Knowledge Check

1. Why should settings have validation rules?
2. Why does the example return a new settings object?
3. What is one accessibility-focused setting?
4. Why should rendering not write settings every frame?
5. What should happen when a command is unknown?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: allowed set, default, validation, menu labels
END

TASK 2
BEGIN
  CONSIDER: min/max, replace, validate after update
END

TASK 3
BEGIN
  CONSIDER: color and text speed for rendering, difficulty for rules
END

TASK 4
BEGIN
  CONSIDER: clear message, default settings, no full local path
END
```

## 🔗 Resources

- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/)

## 🧭 Takeaways

- Settings are data contracts.
- Menu commands should be normalized and validated.
- Save settings after meaningful changes, not during drawing.

