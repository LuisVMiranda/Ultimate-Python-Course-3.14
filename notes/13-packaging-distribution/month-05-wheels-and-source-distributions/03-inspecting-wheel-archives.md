# Inspecting Wheel Archives

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why a wheel can be inspected with ZIP tools.
- Identify common wheel contents, including package files and `.dist-info` metadata.
- Reject suspicious archive member paths before extraction.
- Write a local wheel-inspection helper.

## 🧠 Layman Explanation

A wheel is like a neatly packed suitcase for Python installation. You can open the suitcase and inspect the labels before you unpack it. You should not blindly unpack a suitcase from an unknown sender into an important room.

> Key mental model: inspect archive member names before extraction, especially when the archive did not come from a trusted build.

This lesson uses controlled demo archives. It teaches inspection, not installation.

## 🌍 Why This Matters

Wheel inspection helps answer practical release questions:

- Did the expected package files get included?
- Is there a `.dist-info` directory?
- Does the artifact contain local notes, secrets, or generated junk?
- Are any archive paths unsafe?

Professional packaging work often fails because the artifact contents differ from what the source tree made people expect.

## 📚 Concept Walkthrough

| Wheel Part | Meaning | Why You Inspect It |
|---|---|---|
| `.whl` file | ZIP-format built distribution | Confirms it is an inspectable archive |
| Package directory | Installed Python module files | Confirms importable code is present |
| `.dist-info/METADATA` | Project metadata | Confirms name and version evidence |
| `.dist-info/WHEEL` | Wheel format metadata | Confirms wheel metadata exists |
| Archive member path | Internal path in the ZIP | Must not escape target locations |

## 💻 Code Example

This example creates a small demo wheel-like ZIP file and inspects it without extracting the contents.

```python
from dataclasses import dataclass
from pathlib import PurePosixPath, Path
from zipfile import ZipFile


@dataclass(frozen=True)
class WheelReview:
    name: str
    has_metadata: bool
    has_wheel_file: bool
    unsafe_members: tuple[str, ...]
    package_files: tuple[str, ...]


def is_safe_archive_member(name: str) -> bool:
    path = PurePosixPath(name)
    return not path.is_absolute() and ".." not in path.parts


def create_demo_wheel(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, "w") as archive:
        archive.writestr("ledger_tools/__init__.py", "__version__ = '0.1.0'\n")
        archive.writestr("ledger_tools/report.py", "def label(): return 'demo'\n")
        archive.writestr("ledger_tools-0.1.0.dist-info/METADATA", "Name: ledger-tools\nVersion: 0.1.0\n")
        archive.writestr("ledger_tools-0.1.0.dist-info/WHEEL", "Wheel-Version: 1.0\nRoot-Is-Purelib: true\n")


def review_wheel(path: Path) -> WheelReview:
    with ZipFile(path) as archive:
        names = archive.namelist()

    unsafe = tuple(name for name in names if not is_safe_archive_member(name))
    metadata = tuple(name for name in names if name.endswith(".dist-info/METADATA"))
    wheel_file = tuple(name for name in names if name.endswith(".dist-info/WHEEL"))
    package_files = tuple(name for name in names if name.startswith("ledger_tools/"))

    return WheelReview(
        name=path.name,
        has_metadata=bool(metadata),
        has_wheel_file=bool(wheel_file),
        unsafe_members=unsafe,
        package_files=package_files,
    )


if __name__ == "__main__":
    wheel_path = Path("generated") / "month05-wheel" / "ledger_tools-0.1.0-py3-none-any.whl"
    create_demo_wheel(wheel_path)
    review = review_wheel(wheel_path)
    print(review)
```

The helper uses `PurePosixPath` because ZIP member names use forward slashes. It does not extract files, import code, or trust the archive only because the extension says `.whl`.

## ⚠️ Common Mistakes

- Extracting archives before checking member names.
- Assuming a `.whl` filename guarantees safe contents.
- Looking only for package files and forgetting `.dist-info` metadata.
- Confusing a pure-Python wheel with a platform-specific wheel.
- Ignoring unexpected files because "the build succeeded."

## 💡 Reminder

A wheel is convenient because it is ready to install, but convenience does not remove the need for inspection.

## 🧼 Clean-Code Lens

- Separate archive safety checks from package-specific checks.
- Use tuples in review results when the data should not be mutated later.
- Keep inspection read-only.
- Name checks by the risk they address, such as `unsafe_members`.
- Avoid importing package code while reviewing the archive.

## 🧪 Practice Tasks

1. Add a malicious member name like `../outside.txt` to a copy of the demo archive and predict the review result.
2. Add a check that exactly one `.dist-info/METADATA` file exists.
3. Add a report line that lists package files separately from metadata files.
4. Explain why importing code from a wheel is a different step from inspecting its contents.

## ✅ Knowledge Check

1. Why can a wheel be inspected using ZIP tools?
2. What does a `.dist-info/METADATA` file help prove?
3. Why should archive member paths be checked before extraction?
4. Why does the code use `PurePosixPath` instead of the current operating system path rules?
5. What is one sign that a wheel review needs deeper investigation?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: wheel format, ZIP archive, .whl extension
END

QUESTION 2
BEGIN
  CONSIDER: project name, version, package metadata
END

QUESTION 3
BEGIN
  CONSIDER: path traversal, absolute paths, safe extraction boundary
END

QUESTION 4
BEGIN
  CONSIDER: archive names, forward slash, platform-neutral inspection
END

QUESTION 5
BEGIN
  CONSIDER: missing dist-info, unsafe member, unexpected secret, wrong package
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: zipfile](https://docs.python.org/3.14/library/zipfile.html)
- [Python Packaging User Guide: Binary distribution format](https://packaging.python.org/specifications/binary-distribution-format/)
- [Python Packaging User Guide: Package formats](https://packaging.python.org/discussions/package-formats/)

## 🧭 Takeaways

- Wheels are ZIP-format artifacts that can be inspected without installing.
- `.dist-info` metadata is part of the release evidence.
- Safe archive inspection starts with member names, not extraction.

