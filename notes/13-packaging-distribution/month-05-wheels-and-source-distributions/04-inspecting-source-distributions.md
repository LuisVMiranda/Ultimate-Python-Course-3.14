# Inspecting Source Distributions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a source distribution is for.
- Inspect a `.tar.gz` source distribution without extracting it.
- Identify expected source files and metadata signals.
- Apply safe tar archive member checks.

## 🧠 Layman Explanation

A source distribution is like sending another developer a sealed project folder with build instructions. It usually contains more source-side material than a wheel because someone may need to rebuild the package from source.

> Key mental model: an sdist is for rebuilding and auditing source, so it must include enough source context without leaking private context.

In this lesson, you inspect a controlled `.tar.gz` archive using Python's `tarfile` module. You do not extract untrusted files.

## 🌍 Why This Matters

Some environments cannot use a wheel for a package and must fall back to a source distribution. Security reviewers may also inspect source distributions to understand what was shipped. If your sdist is missing source files or includes private files, the release is not ready.

## 📚 Concept Walkthrough

| Sdist Part | Meaning | Review Question |
|---|---|---|
| Top-level project folder | Root directory inside the archive | Does it match the project and version? |
| `pyproject.toml` | Build configuration | Can the package be rebuilt? |
| `PKG-INFO` | Metadata snapshot | Does metadata match the release? |
| Source package files | Python source code | Is the expected import package included? |
| Tests or docs | Optional source-side context | Are useful files included without secrets? |

## 💻 Code Example

This example creates and inspects a demo source distribution. It lists members and checks for expected files without extracting.

```python
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import io
import tarfile


@dataclass(frozen=True)
class SdistReview:
    name: str
    has_pyproject: bool
    has_pkg_info: bool
    has_source_package: bool
    unsafe_members: tuple[str, ...]


def is_safe_tar_member(name: str) -> bool:
    path = PurePosixPath(name)
    return not path.is_absolute() and ".." not in path.parts


def add_text(archive: tarfile.TarFile, name: str, text: str) -> None:
    data = text.encode("utf-8")
    info = tarfile.TarInfo(name)
    info.size = len(data)
    archive.addfile(info, io.BytesIO(data))


def create_demo_sdist(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    root = "ledger_tools-0.1.0"
    with tarfile.open(path, "w:gz") as archive:
        add_text(archive, f"{root}/pyproject.toml", "[project]\nname = 'ledger-tools'\nversion = '0.1.0'\n")
        add_text(archive, f"{root}/PKG-INFO", "Name: ledger-tools\nVersion: 0.1.0\n")
        add_text(archive, f"{root}/src/ledger_tools/__init__.py", "__version__ = '0.1.0'\n")
        add_text(archive, f"{root}/README.md", "# Ledger Tools\n")


def review_sdist(path: Path) -> SdistReview:
    with tarfile.open(path, "r:gz") as archive:
        names = archive.getnames()

    unsafe = tuple(name for name in names if not is_safe_tar_member(name))
    return SdistReview(
        name=path.name,
        has_pyproject=any(name.endswith("/pyproject.toml") for name in names),
        has_pkg_info=any(name.endswith("/PKG-INFO") for name in names),
        has_source_package=any("/src/ledger_tools/" in name for name in names),
        unsafe_members=unsafe,
    )


if __name__ == "__main__":
    sdist_path = Path("generated") / "month05-sdist" / "ledger_tools-0.1.0.tar.gz"
    create_demo_sdist(sdist_path)
    print(review_sdist(sdist_path))
```

Python 3.14's `tarfile` extraction behavior has safer defaults than older versions, but inspection-first is still the right habit. The safest beginner workflow is to review member names and expected contents before extracting anything.

## ⚠️ Common Mistakes

- Assuming an sdist is just a backup copy of the project folder.
- Extracting tar archives before checking member names.
- Forgetting `pyproject.toml`, which tells build tools how to rebuild.
- Including `.env`, local cache, private test data, or generated reports.
- Believing that a valid tar archive is automatically a valid Python source distribution.

## 💡 Reminder

An sdist should help someone rebuild the package, not expose your private working environment.

## 🧼 Clean-Code Lens

- Keep tar member checks separate from packaging-specific checks.
- Avoid extraction during simple reviews.
- Use explicit expected-file checks.
- Treat archive paths as untrusted input.
- Keep generated demo artifacts under a clearly named folder.

## 🧪 Practice Tasks

1. Add a check that `README.md` exists somewhere in the sdist.
2. Add a forbidden-name scan for `.env` and `secrets`.
3. Compare the sdist expected contents with the wheel expected contents from the previous lesson.
4. Explain why tests may appear in an sdist but not necessarily in a wheel.

## ✅ Knowledge Check

1. What is the main purpose of a source distribution?
2. Which file tells build tools how to rebuild the package?
3. Why should tar member names be checked before extraction?
4. What is one private file pattern that should not appear in a public sdist?
5. Why can an sdist contain more source-side context than a wheel?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: rebuild from source, audit source, fallback installation
END

QUESTION 2
BEGIN
  CONSIDER: pyproject.toml, build-system table
END

QUESTION 3
BEGIN
  CONSIDER: path traversal, absolute paths, extraction boundary
END

QUESTION 4
BEGIN
  CONSIDER: .env, token file, private data, local cache
END

QUESTION 5
BEGIN
  CONSIDER: source files, tests, docs, build context
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tarfile](https://docs.python.org/3.14/library/tarfile.html)
- [Python Packaging User Guide: Source distribution format](https://packaging.python.org/specifications/source-distribution-format/)
- [Python Packaging User Guide: Package formats](https://packaging.python.org/discussions/package-formats/)

## 🧭 Takeaways

- Source distributions help rebuild and audit a package from source.
- A valid tar archive still needs packaging-specific review.
- Inspection-first workflows reduce accidental leaks and extraction risk.

