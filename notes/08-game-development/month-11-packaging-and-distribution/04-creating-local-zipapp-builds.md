# Creating Local Zipapp Builds

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a `.pyz` archive is.
- Create a simple local zipapp build with the Python standard library.
- Inspect a release archive for expected files.
- Understand the limits of zipapps for games with external dependencies.

## 🧠 Layman Explanation

A zipapp is like putting a small Python program into one labeled envelope. The envelope can be handed to another Python interpreter, which opens it and runs the entry file.

> Key mental model: a zipapp can simplify local distribution, but it still depends on a compatible Python interpreter and carefully included files.

## 🌍 Why This Matters

For beginner game projects, `zipapp` is a useful bridge between "loose scripts" and full packaging ecosystems. It teaches entry points, release artifacts, inspection, and repeatable build steps without forcing learners to start with installers or platform-specific bundles.

| Option | Good for | Limitation |
|---|---|---|
| Loose source folder | Development | Easy to miss files |
| `.pyz` zipapp | Small standard-library tools and demos | Still needs Python installed |
| Wheel | Installable Python package | More metadata and build steps |
| Platform bundle | Player convenience | Tooling varies by OS |

## 📚 Concept Walkthrough

The `zipapp` module creates executable Python zip archives. A source directory can contain a `__main__.py` file, or the build can specify an entry point. For this course, the important lesson is not "zipapps are always best." The lesson is that release artifacts should be created by a repeatable command and inspected before handoff.

## 💻 Code Example

```python
import zipapp
import zipfile
from pathlib import Path


def create_demo_source(root: Path) -> Path:
    source = root / "star_orchard_app"
    source.mkdir(parents=True, exist_ok=True)
    (source / "__main__.py").write_text(
        'def main():\n    print("Star Orchard smoke launch")\n\n'
        'if __name__ == "__main__":\n    main()\n',
        encoding="utf-8",
    )
    return source


def build_zipapp(source: Path, output: Path) -> None:
    zipapp.create_archive(source, target=output, interpreter="/usr/bin/env python3")


def archive_contains_main(archive: Path) -> bool:
    with zipfile.ZipFile(archive) as built:
        return "__main__.py" in built.namelist()


def main() -> None:
    root = Path(".release-check-demo")
    root.mkdir(exist_ok=True)
    source = create_demo_source(root)
    archive = root / "star-orchard.pyz"
    build_zipapp(source, archive)
    print({"archive": archive.name, "has_main": archive_contains_main(archive)})


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Building from the wrong folder.
- Forgetting `__main__.py` or the entry point.
- Assuming a zipapp includes external packages automatically.
- Never inspecting the archive after creation.
- Writing build output into the source package.

## 💡 Reminder

The build command should be repeatable. If a release depends on manual dragging and dropping, it is fragile.

## 🧼 Clean-Code Lens

- Put build logic in small functions.
- Write build output to a dedicated release or `dist` folder.
- Inspect artifacts with `zipfile` or a release checklist.
- Keep generated archives out of source control unless there is a deliberate release policy.
- Document interpreter requirements clearly.

## 🧪 Practice Tasks

1. Create a tiny source folder with `__main__.py`.
2. Build a `.pyz` archive and inspect its file list.
3. Add a check that fails if `__main__.py` is missing.
4. Explain when a zipapp may be too limited for a graphical game.

## ✅ Knowledge Check

1. What does `zipapp` create?
2. Why does a zipapp still need a compatible Python interpreter?
3. Why should a build script inspect the archive it created?
4. What is one limitation of using zipapp for dependency-heavy games?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: executable Python zip archive, .pyz artifact
END

CHECK 2
BEGIN
  CONSIDER: Python code, target machine, interpreter version
END

CHECK 3
BEGIN
  CONSIDER: missing entry file, asset inclusion, repeatable release gate
END

CHECK 4
BEGIN
  CONSIDER: third-party packages, native dependencies, platform expectations
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: zipapp](https://docs.python.org/3.14/library/zipapp.html)
- [Official Python 3.14 documentation: zipfile](https://docs.python.org/3.14/library/zipfile.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- `zipapp` is a practical way to teach local release artifacts.
- A build should be created by code or commands, not by memory.
- Inspecting archives catches missing entry points before players do.
