from dataclasses import dataclass


@dataclass(frozen=True)
class GameSettings:
    width: int
    height: int
    volume: float
    fullscreen: bool = False


def validate_settings(settings: GameSettings) -> list[str]:
    issues: list[str] = []
    if not 320 <= settings.width <= 3840:
        issues.append("width out of supported range")
    if not 240 <= settings.height <= 2160:
        issues.append("height out of supported range")
    if not 0.0 <= settings.volume <= 1.0:
        issues.append("volume must be between 0.0 and 1.0")
    return issues


def smoke_test(settings: GameSettings, asset_keys: set[str]) -> dict[str, object]:
    issues = validate_settings(settings)
    for key in {"player", "level-1", "font"}:
        if key not in asset_keys:
            issues.append(f"missing asset key: {key}")
    return {
        "ok": not issues,
        "checks": 3,
        "issues": issues,
    }


def main() -> None:
    result = smoke_test(
        GameSettings(width=960, height=540, volume=0.7),
        {"player", "level-1", "font"},
    )
    print(result)


if __name__ == "__main__":
    main()
