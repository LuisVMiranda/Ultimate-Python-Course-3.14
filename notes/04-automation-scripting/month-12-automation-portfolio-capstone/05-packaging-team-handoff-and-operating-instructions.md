# Packaging, Team Handoff, And Operating Instructions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Package generated evidence into a reviewable ZIP bundle.
- Include only approved handoff files in a bundle.
- Write operating instructions for a teammate.
- Explain packaging limits for beginner automation projects.
- Keep release artifacts small, inspectable, and privacy-aware.

## 🧠 Layman Explanation

Packaging is putting the right papers into the right folder before handing work to someone else. You do not hand over your whole computer. You hand over the README, evidence, handoff note, and any safe generated outputs needed for review.

> Key mental model: a handoff bundle should be small enough to inspect and complete enough to rerun responsibly.

## 🌍 Why This Matters

Internal automation tools often move between developers, analysts, QA teammates, and operations staff. A portfolio project should show that you can prepare a professional handoff: clear instructions, minimal files, no secrets, and a repeatable way to inspect the result.

This lesson applies the Packaging and Distribution Agent's handoff usability lens without jumping into full package publishing. A ZIP bundle is enough for beginner automation evidence; later realms can cover `pyproject.toml`, wheels, release workflows, and supply-chain review in more depth.

## 📚 Concept Walkthrough

| Handoff Artifact | Purpose | Include In Bundle? |
|---|---|---|
| `README.md` | explains purpose and commands | yes |
| `HANDOFF.md` | explains this run | yes |
| `run-evidence.json` | machine-readable evidence | yes |
| source code | reviewed in repository | no, link from README for now |
| secrets or `.env` files | private configuration | never |
| raw customer files | private input data | never |

## 💻 Code Example

```python
from __future__ import annotations

import zipfile
from pathlib import Path


ALLOWED_BUNDLE_SUFFIXES = {".md", ".json"}


def approved_handoff_files(output_dir: Path) -> list[Path]:
    files: list[Path] = []
    for item in sorted(output_dir.iterdir()):
        if not item.is_file():
            continue
        if item.suffix.lower() in ALLOWED_BUNDLE_SUFFIXES:
            files.append(item)
    return files


def create_handoff_bundle(output_dir: Path, bundle_path: Path) -> Path:
    root = output_dir.resolve()
    target = bundle_path.resolve()
    if not target.parent.is_relative_to(root):
        raise ValueError("bundle must be written inside the output directory")

    files = approved_handoff_files(root)
    with zipfile.ZipFile(target, mode="w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in files:
            archive.write(file_path, arcname=file_path.name)
    return target


def main() -> None:
    output = Path(".verification-temp") / "month12-package"
    output.mkdir(parents=True, exist_ok=True)
    (output / "README.md").write_text("# Toolkit\nRun dry-run first.\n", encoding="utf-8", newline="\n")
    (output / "HANDOFF.md").write_text("# Handoff\nReview evidence.\n", encoding="utf-8", newline="\n")
    (output / "run-evidence.json").write_text('{"schema_version": 1}\n', encoding="utf-8", newline="\n")
    (output / ".env").write_text("SECRET=never bundle this\n", encoding="utf-8", newline="\n")

    bundle = create_handoff_bundle(output, output / "handoff-bundle.zip")
    with zipfile.ZipFile(bundle) as archive:
        print(sorted(archive.namelist()))


if __name__ == "__main__":
    main()
```

The bundle includes Markdown and JSON files only. It leaves `.env` out because secrets never belong in a handoff artifact.

## ⚠️ Common Mistakes

- Zipping an entire project folder without reviewing the contents.
- Including `.env`, tokens, cache folders, or private input files.
- Forgetting operating instructions because the script feels obvious to the author.
- Creating a bundle with absolute paths inside it.
- Treating a ZIP as a substitute for tests or code review.

## 💡 Reminder

Package only what a reviewer needs. Leave private inputs, local caches, secrets, and unrelated files out.

## 🧼 Clean-Code Lens

- Use an allowlist for bundle file types.
- Keep archive names simple and relative.
- Write the bundle inside the approved output folder.
- Keep operating instructions short and command-oriented.
- Treat packaging as a review step, not a dumping step.

## 🧪 Practice Tasks

1. Add `.txt` to the allowlist only for `OPERATING-NOTES.txt`.
2. Add a maximum bundle file count.
3. Add a test that proves `.env` is not bundled.
4. Add a README section with dry-run and apply commands.
5. Add a bundle manifest JSON file before zipping.

## ✅ Knowledge Check

1. Why should bundle contents use an allowlist?
2. Why should secrets never be included in a handoff bundle?
3. What is the difference between a repository and a handoff bundle?
4. Why should archive names be relative?
5. Why is a ZIP bundle not enough without tests?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: README, HANDOFF, evidence JSON, allowlist, ZIP
  WATCH: .env, private inputs, absolute archive names, whole-folder zips
  REVIEW: small bundle, inspectable files, clear operating instructions
END
```

## 🔗 Resources

- [Official Python 3.14 `zipfile` documentation](https://docs.python.org/3.14/library/zipfile.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)

## 🧭 Takeaways

- A handoff bundle should be small, explicit, and privacy-aware.
- Allowlisted packaging is safer than whole-folder zipping.
- Operating instructions are part of professional automation delivery.
