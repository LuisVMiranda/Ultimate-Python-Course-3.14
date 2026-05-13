# Packaging Assets And Resource Paths

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why packaged assets need a declared contract.
- Validate asset paths before including them in a build.
- Avoid absolute paths in player-facing releases.
- Describe when `importlib.resources` helps packaged Python projects read bundled files.

## 🧠 Layman Explanation

Assets are the game's props: images, sounds, level files, fonts, and text. Packaging them is like packing a stage show. The actor cannot perform if the script, costume, or sound cue is missing.

> Key mental model: every asset in a release should be known by a stable project name, not by where it happened to live on your computer.

## 🌍 Why This Matters

Games often fail after packaging because the code says "open `C:\Users\Me\Desktop\game\assets\level1.json`." That path works only on one machine. Professional projects use relative asset names, package resources, or validated data folders so builds behave consistently.

| Asset concern | Good habit | Why it helps |
|---|---|---|
| Missing files | Declare required assets | Catches release breaks early |
| Unsafe paths | Reject absolute paths and `..` | Prevents path traversal mistakes |
| Asset types | Allow known suffixes | Reduces accidental junk |
| Runtime lookup | Use resource APIs or project-relative roots | Works outside the source tree |

## 📚 Concept Walkthrough

Python's `importlib.resources` can read files included inside importable packages. This matters when a game grows from loose scripts into a package installed from a wheel or run from an archive. For beginner release checks, start by validating the asset manifest before touching the filesystem.

## 💻 Code Example

```python
from dataclasses import dataclass
from pathlib import PurePosixPath


ALLOWED_SUFFIXES = {".json", ".png", ".wav", ".txt"}


@dataclass(frozen=True)
class AssetEntry:
    key: str
    path: str


def validate_asset(entry: AssetEntry) -> list[str]:
    issues: list[str] = []
    path = PurePosixPath(entry.path)
    if not entry.key.strip():
        issues.append("asset key is empty")
    if path.is_absolute():
        issues.append("asset path must be relative")
    if ".." in path.parts:
        issues.append("asset path must not climb out of the project")
    if path.suffix.lower() not in ALLOWED_SUFFIXES:
        issues.append(f"unsupported asset suffix: {path.suffix}")
    if len(path.parts) < 2:
        issues.append("asset path should include a category folder")
    return issues


def validate_manifest(entries: tuple[AssetEntry, ...]) -> dict[str, list[str]]:
    return {
        entry.key: problems
        for entry in entries
        if (problems := validate_asset(entry))
    }


def main() -> None:
    manifest = (
        AssetEntry("level-1", "levels/level01.json"),
        AssetEntry("jump", "audio/jump.wav"),
        AssetEntry("bad", "../private/debug.log"),
    )
    print(validate_manifest(manifest))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Using absolute paths from the developer's computer.
- Letting asset names drift between code and manifest files.
- Including every file in an asset folder without reviewing size or type.
- Loading assets repeatedly inside the game loop.
- Treating player-created or editor-created asset files as trusted input.

## 💡 Reminder

Asset loading is a boundary. Validate names and paths before the game trusts them.

## 🧼 Clean-Code Lens

- Store asset keys in one manifest instead of scattering strings everywhere.
- Reject suspicious paths before file access.
- Keep loading outside the per-frame update loop.
- Separate asset validation from rendering code.
- Keep packaged data small and intentional.

## 🧪 Practice Tasks

1. Create a manifest for three image assets and two level files.
2. Add a check that rejects empty path segments.
3. Explain why `../save.json` should not be accepted as an asset path.
4. Describe how a packaged game could use `importlib.resources` to read bundled data.

## ✅ Knowledge Check

1. Why are absolute asset paths a release problem?
2. What does `..` mean in a path, and why should asset manifests reject it?
3. Why should asset loading usually happen before the main frame loop?
4. What kind of project can benefit from `importlib.resources`?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: other machines, private folders, reproducible builds
END

CHECK 2
BEGIN
  CONSIDER: parent directory, project boundary, path traversal
END

CHECK 3
BEGIN
  CONSIDER: frame budget, repeated I/O, smoother gameplay
END

CHECK 4
BEGIN
  CONSIDER: importable package, bundled files, archives or wheels
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: importlib.resources](https://docs.python.org/3.14/library/importlib.resources.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python Packaging User Guide: Package data](https://packaging.python.org/en/latest/guides/using-manifest-in/)

## 🧭 Takeaways

- Packaged assets need stable names and validated paths.
- Asset validation protects correctness, security, and player experience.
- Resource APIs help packaged projects avoid source-tree-only assumptions.
