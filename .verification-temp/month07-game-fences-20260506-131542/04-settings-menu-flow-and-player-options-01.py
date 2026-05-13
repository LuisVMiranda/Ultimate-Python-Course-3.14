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
