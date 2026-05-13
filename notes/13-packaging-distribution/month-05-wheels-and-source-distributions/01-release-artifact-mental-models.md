# Release Artifact Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between a source tree, a build artifact, and a published release.
- Describe why Python projects usually produce both a wheel and a source distribution.
- Identify what should never be placed inside a public artifact.
- Use a small Python checklist to classify artifact filenames.

## 🧠 Layman Explanation

Think of a Python project like a restaurant recipe. The source tree is the kitchen notebook: it contains the recipe, notes, ingredients, tests, and setup instructions. A wheel is more like a boxed meal that is ready to heat and serve. A source distribution is the recipe bundle that lets another kitchen rebuild the meal if needed.

> Key mental model: a release artifact is not your project folder; it is a packaged promise about one specific version.

This distinction matters because professional teams do not ship whatever happens to be on a laptop. They ship reviewed artifacts that can be inspected, stored, installed, and traced back to a version.

## 🌍 Why This Matters

In real work, packaging mistakes become support tickets. A missing file in a wheel can break installation. A secret in a source distribution can leak private information. A version mismatch can make a release impossible to debug later.

This lesson gives you vocabulary before commands. You should be able to explain what you are building before you run a build tool.

## 📚 Concept Walkthrough

| Concept | Plain Meaning | Professional Use |
|---|---|---|
| Source tree | The working project files before building | Code review, tests, documentation, release preparation |
| Build artifact | A file produced from the source tree | Something that can be inspected or distributed |
| Wheel | A built distribution with `.whl` extension | Fast install for compatible Python environments |
| Source distribution | A source archive, usually `.tar.gz` | Rebuild from source, audit raw project files |
| Published release | Artifacts uploaded to a package index or release page | What other people can download and install |

## 💻 Code Example

The following example classifies artifact filenames. It does not install, upload, or extract anything.

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ArtifactSummary:
    name: str
    kind: str
    safe_to_inspect_locally: bool
    note: str


def classify_artifact(path: Path) -> ArtifactSummary:
    name = path.name

    if name.endswith(".whl"):
        return ArtifactSummary(name, "wheel", True, "ZIP-based built distribution")

    if name.endswith(".tar.gz"):
        return ArtifactSummary(name, "sdist", True, "tar archive with source files")

    if name.endswith(".zip"):
        return ArtifactSummary(name, "archive", False, "not every ZIP is a wheel")

    return ArtifactSummary(name, "unknown", False, "not a standard release artifact")


def summarize(paths: list[Path]) -> list[ArtifactSummary]:
    return [classify_artifact(path) for path in paths]


if __name__ == "__main__":
    demo_paths = [
        Path("ledger-tools-0.1.0-py3-none-any.whl"),
        Path("ledger-tools-0.1.0.tar.gz"),
        Path("notes.zip"),
        Path("README.md"),
    ]

    for item in summarize(demo_paths):
        print(f"{item.name}: {item.kind} - {item.note}")
```

This is intentionally conservative. A `.whl` file is a kind of ZIP archive, but a random `.zip` file is not a Python wheel. Real tools inspect metadata too; filename checks are only the first signal.

## ⚠️ Common Mistakes

- Treating the project folder and the release artifact as the same thing.
- Uploading artifacts before inspecting what they contain.
- Assuming a wheel and sdist always contain the same files.
- Putting `.env` files, private URLs, local paths, or test secrets into package data.
- Confusing an import package name, such as `ledger_tools`, with a distribution name, such as `ledger-tools`.

## 💡 Reminder

Before you ask "how do I upload this?", ask "what exactly did I build, and can I prove it contains the right files?"

## 🧼 Clean-Code Lens

- Keep artifact checks in small functions so they can be tested.
- Use `pathlib.Path` instead of manual path string slicing.
- Return structured data instead of printing from every helper.
- Treat names as hints, not proof.
- Keep release-review code local-only and credential-free.

## 🧪 Practice Tasks

1. Add a filename ending in `.tar.bz2` to the demo input and decide whether your classifier should accept it.
2. Add a field named `needs_deeper_inspection` to the summary.
3. Write down three files that should not appear in a public artifact.
4. Explain why a project can have the distribution name `ledger-tools` but import as `ledger_tools`.

## ✅ Knowledge Check

1. What is the difference between a source tree and a build artifact?
2. Why is a wheel usually faster to install than a source distribution?
3. Why is a filename check not enough proof that an artifact is valid?
4. What private information should be kept out of public artifacts?
5. Why should a team inspect artifacts before publishing them?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: working files, produced file, version boundary
END

QUESTION 2
BEGIN
  CONSIDER: built distribution, no local build step, compatible environment
END

QUESTION 3
BEGIN
  CONSIDER: metadata, archive contents, malicious or mistaken names
END

QUESTION 4
BEGIN
  CONSIDER: secrets, tokens, private paths, environment files, internal URLs
END

QUESTION 5
BEGIN
  CONSIDER: repeatability, support, trust, release evidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python Packaging User Guide: Package formats](https://packaging.python.org/discussions/package-formats/)
- [Python Packaging User Guide: The packaging flow](https://packaging.python.org/en/latest/flow/)

## 🧭 Takeaways

- A release artifact is a reviewed output, not a random copy of the project folder.
- Wheels and source distributions serve different installation and audit needs.
- Local inspection is a professional habit before publishing.

