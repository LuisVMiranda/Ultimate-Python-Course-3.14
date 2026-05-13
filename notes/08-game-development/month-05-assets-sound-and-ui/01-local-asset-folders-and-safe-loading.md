# Local Asset Folders and Safe Loading

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why game assets need a predictable folder structure.
- Validate local asset names before any image or sound is loaded.
- Use `pathlib.Path` to describe asset locations clearly.
- Keep asset loading separate from gameplay rules.

## 🧠 Layman Explanation

Game assets are the files that make a game feel alive: images, sound effects, music, fonts, levels, and sometimes configuration files. A beginner often thinks, "I will just load the file name where I need it." That works for one experiment, but it becomes brittle as soon as the project grows.

A professional game project treats assets like ingredients in a kitchen. You label where they live, check that they are allowed, and prepare them before the rush begins. The gameplay loop should not be guessing file paths while the player is moving.

> Key mental model: load assets at the boundary; use prepared objects inside the game.

## 🌍 Why This Matters

Asset mistakes are common in real projects. A game may work on the developer's machine but fail after packaging because a path is wrong. A menu may lag because it reloads the same image every frame. A future level file may accidentally point outside the project folder if paths are not checked.

| Asset Habit | Why It Matters |
|---|---|
| One asset root | Makes packaging and review easier |
| Manifest of expected files | Documents what the game needs |
| Path validation | Prevents accidental unsafe file access |
| Load once, reuse many times | Avoids repeated disk work during gameplay |
| Placeholder fallback | Keeps prototypes runnable before final art exists |

## 📚 Concept Walkthrough

An asset manifest is a small catalog. It says, "This game expects a player image, a coin image, a click sound, and a font." Early in the course, you can validate the names without requiring real files yet. Later, you can replace placeholders with actual loaded `pygame.Surface` or `pygame.mixer.Sound` objects.

| Term | Plain Meaning | Practical Use |
|---|---|---|
| Asset root | The folder assets must stay inside | `assets/` |
| Relative path | A path from the asset root | `images/player.png` |
| Manifest | A list of expected assets | startup validation |
| Prepared asset | Loaded object ready for the game | cached surface or sound |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import unittest


ALLOWED_EXTENSIONS = {".png", ".bmp", ".wav", ".ogg", ".ttf"}


@dataclass(frozen=True)
class AssetRequest:
    key: str
    relative_path: str
    required: bool = True


@dataclass(frozen=True)
class AssetPlan:
    root: Path
    requests: tuple[AssetRequest, ...]


def normalize_asset_path(relative_path: str) -> PurePosixPath:
    candidate = PurePosixPath(relative_path)
    if candidate.is_absolute():
        raise ValueError("Asset paths must be relative to the asset folder.")
    if ".." in candidate.parts:
        raise ValueError("Asset paths must not climb outside the asset folder.")
    if candidate.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported asset extension: {candidate.suffix}")
    if len(candidate.parts) < 2:
        raise ValueError("Use a category folder such as images/player.png.")
    return candidate


def validate_asset_plan(plan: AssetPlan) -> dict[str, Path]:
    resolved: dict[str, Path] = {}
    seen_keys: set[str] = set()

    for request in plan.requests:
        if request.key in seen_keys:
            raise ValueError(f"Duplicate asset key: {request.key}")
        seen_keys.add(request.key)

        safe_relative = normalize_asset_path(request.relative_path)
        resolved[request.key] = plan.root.joinpath(*safe_relative.parts)

    return resolved


def build_demo_plan() -> AssetPlan:
    return AssetPlan(
        root=Path("assets"),
        requests=(
            AssetRequest("player", "images/player.png"),
            AssetRequest("coin", "images/coin.png"),
            AssetRequest("click", "audio/click.wav", required=False),
            AssetRequest("hud_font", "fonts/ui.ttf", required=False),
        ),
    )


class AssetPlanTests(unittest.TestCase):
    def test_valid_plan_resolves_under_asset_root(self) -> None:
        resolved = validate_asset_plan(build_demo_plan())
        self.assertEqual(resolved["player"], Path("assets") / "images" / "player.png")

    def test_parent_directory_is_rejected(self) -> None:
        plan = AssetPlan(Path("assets"), (AssetRequest("bad", "../secret.txt"),))
        with self.assertRaises(ValueError):
            validate_asset_plan(plan)

    def test_duplicate_keys_are_rejected(self) -> None:
        plan = AssetPlan(
            Path("assets"),
            (
                AssetRequest("player", "images/player.png"),
                AssetRequest("player", "images/hero.png"),
            ),
        )
        with self.assertRaises(ValueError):
            validate_asset_plan(plan)


if __name__ == "__main__":
    unittest.main()
```

This example does not load real files yet. It validates the contract first. That habit matters because future assets are local input, and local input still deserves boundaries.

## ⚠️ Common Mistakes

- Loading images inside the frame loop.
- Building file paths with raw string concatenation.
- Letting `../` appear in asset names.
- Allowing any file extension because "it is just local."
- Mixing asset validation with player movement rules.

## 💡 Reminder

The asset folder is a boundary. Validate it once, then let the rest of the game use prepared names and objects.

## 🧼 Clean-Code Lens

- Keep manifest validation in its own module.
- Use `Path` for real filesystem paths and `PurePosixPath` for manifest-style relative paths.
- Keep asset keys stable, such as `player`, `coin`, and `click`.
- Fail early with clear messages when the asset contract is broken.
- Treat future asset packs as untrusted local input until validated.

## 🧪 Practice Tasks

1. Add a `music/theme.ogg` optional request to the manifest.
2. Add `.json` to the allowed extension set only for future level metadata, then explain the extra validation it would need.
3. Write a function that reports missing required files without loading them.
4. Rename the `coin` key to `collectible` and update the tests.
5. Split the manifest code into `assets.py` and keep tests in `test_assets.py`.

## ✅ Knowledge Check

1. Why should a game validate asset paths before loading files?
2. What is the difference between an asset key and an asset path?
3. Why does the example reject `..` path parts?
4. Why should assets be loaded before the main frame loop?
5. Which part of the code would change if real image loading were added later?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: local boundary, packaging, clear startup failure
END

CHECK 2
BEGIN
  COMPARE: stable name used by code, file location on disk
END

CHECK 3
BEGIN
  WATCH: folder escape, accidental private files, unsafe future packs
END

CHECK 4
BEGIN
  CONSIDER: performance, repeated disk reads, frame stability
END

CHECK 5
BEGIN
  LOOK AT: validate_asset_plan output, loader layer, prepared assets
END
```

## 🔗 Resources

- [Official Python 3.14 pathlib documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [pygame-ce image documentation](https://pyga.me/docs/ref/image.html)

## 🧭 Takeaways

- Asset loading is part of architecture, not decoration.
- Validate local paths before they become file operations.
- A manifest makes small prototypes easier to package, test, and review.
