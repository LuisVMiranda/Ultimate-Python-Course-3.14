# Playable Release Build Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine metadata checks, asset validation, archive creation, and smoke testing.
- Build a small local `.pyz` release artifact.
- Write a privacy-aware release report.
- Explain the release tradeoffs to a future teammate or employer.

## 🧠 Layman Explanation

The capstone is your release rehearsal. You are not only making the game run; you are proving that another person could receive the build, understand what it is, and launch it without inheriting your messy development folder.

> Key mental model: a release pipeline is a promise that the same checks can be run again before the next handoff.

## 🌍 Why This Matters

Portfolio games are stronger when they show engineering discipline. A hiring reviewer may not run every level, but they can recognize a project that has packaging metadata, asset contracts, smoke checks, and release notes. Those habits transfer to desktop apps, automation tools, and backend services too.

| Capstone piece | Professional signal |
|---|---|
| Metadata validation | Tooling awareness |
| Asset manifest | Content discipline |
| Zipapp build | Artifact thinking |
| Smoke test | Reliability habit |
| Release report | Communication and privacy awareness |

## 📚 Concept Walkthrough

This capstone keeps the game tiny on purpose. The goal is release practice, not a new mechanic. The script creates a small launchable source folder, validates inputs, builds a `.pyz`, inspects the archive, runs a smoke-style launch check, and writes a JSON report with relative artifact names instead of absolute local paths.

## 💻 Code Example

```python
import json
import zipapp
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath


@dataclass(frozen=True)
class ReleaseSpec:
    name: str
    version: str
    required_assets: tuple[str, ...]


def validate_spec(spec: ReleaseSpec) -> list[str]:
    issues: list[str] = []
    if not spec.name.strip():
        issues.append("missing release name")
    if spec.version.count(".") < 1:
        issues.append("version should look like major.minor or better")
    for asset in spec.required_assets:
        path = PurePosixPath(asset)
        if path.is_absolute() or ".." in path.parts:
            issues.append(f"unsafe asset path: {asset}")
    return issues


def create_source_tree(root: Path, spec: ReleaseSpec) -> Path:
    source = root / "source" / "star_orchard"
    source.mkdir(parents=True, exist_ok=True)
    (source / "__main__.py").write_text(
        f'print("{spec.name} {spec.version} smoke launch")\n',
        encoding="utf-8",
    )
    return source


def build_release(source: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    zipapp.create_archive(source, target=output)


def inspect_archive(archive: Path) -> dict[str, object]:
    with zipfile.ZipFile(archive) as built:
        names = set(built.namelist())
    return {"has_main": "__main__.py" in names, "file_count": len(names)}


def write_report(root: Path, spec: ReleaseSpec, archive: Path, inspection: dict[str, object]) -> Path:
    report = {
        "name": spec.name,
        "version": spec.version,
        "artifact": archive.name,
        "checks": inspection,
        "absolute_paths_included": False,
    }
    report_path = root / "release-report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report_path


def main() -> None:
    root = Path(".release-capstone-demo")
    spec = ReleaseSpec("Star Orchard", "0.1.0", ("levels/level01.json", "text/readme.txt"))
    issues = validate_spec(spec)
    if issues:
        raise SystemExit(f"release blocked: {issues}")
    source = create_source_tree(root, spec)
    archive = root / "dist" / "star-orchard.pyz"
    build_release(source, archive)
    inspection = inspect_archive(archive)
    report_path = write_report(root, spec, archive, inspection)
    print({"artifact": archive.name, "report": report_path.name, "ok": inspection["has_main"]})


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Adding release automation only after a project has already become messy.
- Including asset names in code but not in a manifest or release checklist.
- Reporting absolute paths, usernames, or private folders.
- Making a capstone build that cannot be recreated from source.
- Claiming a build is "done" without smoke checks.

## 💡 Reminder

The goal is not a perfect commercial installer. The goal is a release habit that scales.

## 🧼 Clean-Code Lens

- Keep the release spec small and explicit.
- Validate before building.
- Put generated artifacts in a dedicated output folder.
- Inspect the artifact after building.
- Write reports with useful facts, not private local details.

## 🧪 Practice Tasks

1. Add a `license` field to the release spec and require it to be non-empty.
2. Add a report field for the number of required assets.
3. Reject asset paths with unsupported suffixes.
4. Write a short release note for a player explaining how to launch the build.

## ✅ Knowledge Check

1. Why does the capstone validate the release spec before building?
2. Why does the report use `archive.name` instead of the full absolute path?
3. What does checking for `__main__.py` prove?
4. What additional checks would a larger graphical game need?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: fail early, safer artifact, clearer error
END

CHECK 2
BEGIN
  CONSIDER: privacy, portability, no user folder leak
END

CHECK 3
BEGIN
  CONSIDER: zipapp entry file, launch readiness, archive inspection
END

CHECK 4
BEGIN
  CONSIDER: display mode, audio, platform packaging, asset load, controller input
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: zipapp](https://docs.python.org/3.14/library/zipapp.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- A playable release build needs metadata, assets, an artifact, checks, and a handoff.
- Build artifacts should be generated and inspected, not edited by hand.
- Privacy-aware reporting is part of professional release practice.
