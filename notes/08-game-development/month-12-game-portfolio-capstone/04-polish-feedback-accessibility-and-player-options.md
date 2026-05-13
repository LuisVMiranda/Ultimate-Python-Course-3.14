# Polish, Feedback, Accessibility, And Player Options

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain polish as clear feedback, not decoration alone.
- Add player options that support accessibility and comfort.
- Keep options validated and separate from core rules.
- Avoid expensive polish that hurts frame timing.

## 🧠 Layman Explanation

Polish is how the game talks back to the player. A score change, health flash, pause label, color choice, and restart hint all tell the player what happened. Accessibility means more players can understand and control that conversation.

> Key mental model: polish is useful when it makes the game clearer, fairer, or more comfortable.

## 🌍 Why This Matters

Beginner games often fail silently. The player gets hit but does not know why. A star disappears but the score is hard to see. The game ends but offers no restart path. Small feedback improvements can make a simple game feel intentional.

| Polish area | Good capstone choice | Risk to avoid |
|---|---|---|
| Visual feedback | Clear health and score labels | Tiny text or low contrast |
| Controls | Arrow keys and WASD | One keyboard layout only |
| Difficulty | Normal and relaxed modes | Hidden rule changes |
| Motion | Stable frame cap | Per-frame asset reloading |
| Reports | Local summary only | Private path or username leakage |

## 📚 Concept Walkthrough

Player options should be small, validated, and understandable:

- `high_contrast`: use stronger colors.
- `reduced_motion`: avoid flashing or rapid animation.
- `difficulty`: adjust hazard speed or health, but document it.
- `show_debug`: useful for development, off by default for release.

Options are not a place to store personal data. A portfolio game does not need the player's real name, email, location, or account.

## 💻 Code Example

```python
from dataclasses import dataclass


VALID_DIFFICULTIES = {"relaxed", "normal", "challenge"}


@dataclass(frozen=True)
class PlayerOptions:
    difficulty: str = "normal"
    high_contrast: bool = False
    reduced_motion: bool = False
    show_debug: bool = False


def validate_options(options: PlayerOptions) -> list[str]:
    issues: list[str] = []
    if options.difficulty not in VALID_DIFFICULTIES:
        issues.append(f"unsupported difficulty: {options.difficulty}")
    return issues


def hazard_speed_for(options: PlayerOptions) -> int:
    speeds = {"relaxed": 1, "normal": 2, "challenge": 3}
    return speeds[options.difficulty]


def palette_for(options: PlayerOptions) -> dict[str, str]:
    if options.high_contrast:
        return {"background": "black", "player": "white", "star": "yellow", "hazard": "red"}
    return {"background": "navy", "player": "sky", "star": "gold", "hazard": "tomato"}


def describe_feedback(options: PlayerOptions) -> list[str]:
    feedback = ["show score", "show health", "show restart hint"]
    if not options.reduced_motion:
        feedback.append("brief collection pulse")
    if options.show_debug:
        feedback.append("show hit boxes during development")
    return feedback


def main() -> None:
    options = PlayerOptions(difficulty="relaxed", high_contrast=True, reduced_motion=True)
    issues = validate_options(options)
    if issues:
        raise SystemExit(issues)
    print({"speed": hazard_speed_for(options), "palette": palette_for(options)})
    print(describe_feedback(options))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating accessibility as a final optional extra.
- Adding color-only feedback with no text or shape backup.
- Saving unnecessary personal details in settings.
- Making "easy mode" hidden or unclear.
- Reloading fonts, images, or sounds every frame.

## 💡 Reminder

A polished capstone should help the player understand what is happening without needing the developer beside them.

## 🧼 Clean-Code Lens

- Validate option values before using them.
- Keep defaults reasonable.
- Use named option fields instead of loose dictionaries in core code.
- Cache reusable visual assets and fonts in the renderer.
- Keep debug overlays easy to disable.

## 🧪 Practice Tasks

1. Add a `mute_audio` option and describe how the renderer or audio system would use it.
2. Write a relaxed-mode rule that gives the player one extra health point.
3. Add a high-contrast palette entry for UI text.
4. Explain why options should not include real player identity for this capstone.

## ✅ Knowledge Check

1. What is the difference between polish and decoration?
2. Why should reduced-motion settings affect visual effects?
3. Why are option validators useful before gameplay starts?
4. What privacy risk appears when settings store unnecessary personal data?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: clarity, feedback, player understanding, not only visuals
END

CHECK 2
BEGIN
  CONSIDER: comfort, accessibility, flashing, motion sensitivity
END

CHECK 3
BEGIN
  CONSIDER: fail early, predictable rules, clear error message
END

CHECK 4
BEGIN
  CONSIDER: data minimization, portfolio game, local privacy
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [pygame-ce documentation: Font module](https://pyga.me/docs/ref/font.html)
- [Game accessibility guidelines: Basic guidelines](https://gameaccessibilityguidelines.com/basic/)

## 🧭 Takeaways

- Polish should make gameplay clearer and more comfortable.
- Accessibility options are part of professional care.
- Settings are a privacy boundary, even in a small local game.
