# Release Smoke Tests And Player Launch Checks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a release smoke test proves.
- Design a launch check that does not require a full interactive session.
- Validate configuration values before a game starts.
- Keep smoke-test output useful and privacy-aware.

## 🧠 Layman Explanation

A smoke test is like turning on a console to see whether it powers up before inviting people to play. It does not prove the whole game is perfect, but it catches obvious release failures quickly.

> Key mental model: a smoke test asks, "Can this build start safely enough for deeper testing?"

## 🌍 Why This Matters

Player launch failures are embarrassing because they happen before the game has a chance to be fun. A smoke test checks the boring essentials: metadata exists, settings are valid, the launch mode exits quickly, and output does not reveal private paths.

| Smoke-check area | Example | Why it matters |
|---|---|---|
| Metadata | name and version present | Identifies the build |
| Settings | width, height, volume | Prevents invalid startup state |
| Assets | required keys declared | Catches missing content |
| Launch mode | `--smoke-test` exits | Supports automation |
| Output | no absolute private paths | Protects privacy |

## 📚 Concept Walkthrough

Release smoke tests should be fast, deterministic, and safe to run repeatedly. A graphical game can support a `--smoke-test` mode that initializes configuration, validates assets, prints a short result, and exits before opening a real game window.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Making smoke tests require keyboard or mouse input.
- Printing full local paths in release reports.
- Treating smoke tests as a replacement for real gameplay testing.
- Letting invalid settings reach the renderer or audio system.
- Checking only the source tree and never the built artifact.

## 💡 Reminder

A smoke test should be quick enough to run every time you build.

## 🧼 Clean-Code Lens

- Keep validation pure where possible.
- Return structured results instead of only printing text.
- Make launch checks deterministic.
- Keep private machine paths out of reports.
- Test release artifacts, not just source files.

## 🧪 Practice Tasks

1. Add a smoke-test check for a required `menu` asset key.
2. Add a validation rule for maximum volume.
3. Write a one-line release report that says whether smoke checks passed.
4. Explain what a smoke test does not prove.

## ✅ Knowledge Check

1. What is the purpose of a release smoke test?
2. Why should smoke tests avoid interactive input?
3. Why should settings be validated before launching the renderer?
4. Why is a passing smoke test not the same as a complete QA pass?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: quick launch confidence, obvious failure detection
END

CHECK 2
BEGIN
  CONSIDER: automation, repeatability, no human required
END

CHECK 3
BEGIN
  CONSIDER: safe startup state, clear errors, player experience
END

CHECK 4
BEGIN
  CONSIDER: limited scope, deeper gameplay tests, platform checks
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Python Packaging User Guide: Packaging and distributing projects](https://packaging.python.org/en/latest/)

## 🧭 Takeaways

- Smoke tests catch launch-breaking mistakes early.
- Release checks should be fast, deterministic, and non-interactive.
- Passing smoke checks is a start, not the whole release process.
