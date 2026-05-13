# Testing Edge Cases And Path Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Identify common file and path edge cases.
- Test path boundaries with `Path.resolve()`.
- Reject names that would write outside the intended folder.
- Handle extensions, hidden files, directories, and empty names deliberately.
- Explain why path tests are security tests as well as correctness tests.

## 🧠 Layman Explanation

An edge case is the weird input that still happens in real life. For file tools, that can mean a filename with no extension, a hidden file, a folder mixed in with files, or a path that tries to sneak outside the allowed workspace.

Testing edge cases is like checking the side doors before opening a store. The front door may work, but side doors can still create trouble.

> Key mental model: every file tool has a boundary, and tests should prove the program stays inside it.

## 🌍 Why This Matters

File tools often handle user-supplied paths. If a program joins paths carelessly, a value like `../outside.txt` can point outside the intended folder. Even when the program is local-only, boundary mistakes can overwrite important files or expose private folder names.

| Edge Case | Why It Matters |
|---|---|
| No extension | The organizer needs a fallback category. |
| Hidden file | Some systems use hidden files for metadata. |
| Directory instead of file | Moving folders accidentally can be destructive. |
| `..` path segment | May escape the intended workspace. |
| Existing destination | May overwrite work silently. |

## 📚 Concept Walkthrough

A path boundary test usually checks two questions:

| Question | Example |
|---|---|
| Is this path inside the allowed root? | `root / "safe.txt"` should pass. |
| Can this path escape the allowed root? | `root / "../outside.txt"` should fail after resolution. |

`Path.resolve()` asks the operating system for a normalized absolute path. You can compare the resolved candidate with the resolved allowed root.

## 💻 Code Example: Test Path Safety Rules

Save this as `test_path_boundaries.py`. Run it with `python test_path_boundaries.py` or `pytest test_path_boundaries.py`.

```python
from __future__ import annotations

from pathlib import Path

import pytest


def is_inside_root(root: Path, candidate: Path) -> bool:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    return resolved_candidate == resolved_root or resolved_root in resolved_candidate.parents


def safe_child_path(root: Path, user_name: str) -> Path:
    if not user_name.strip():
        raise ValueError("file name is required")
    if Path(user_name).name != user_name:
        raise ValueError("file name must not contain path separators")

    candidate = root / user_name
    if not is_inside_root(root, candidate):
        raise ValueError("file path escapes the allowed folder")
    return candidate


def extension_bucket(path: Path) -> str:
    if path.is_dir():
        return "folders"
    if path.name.startswith("."):
        return "hidden"
    suffix = path.suffix.lower().lstrip(".")
    if not suffix:
        return "no-extension"
    return suffix


def test_safe_child_accepts_plain_filename(tmp_path: Path) -> None:
    assert safe_child_path(tmp_path, "report.txt") == tmp_path / "report.txt"


@pytest.mark.parametrize(
    "user_name",
    ["../outside.txt", "nested/report.txt", r"nested\report.txt"],
    ids=["parent traversal", "posix separator", "windows separator"],
)
def test_safe_child_rejects_path_segments(tmp_path: Path, user_name: str) -> None:
    with pytest.raises(ValueError, match="file name must not contain path separators"):
        safe_child_path(tmp_path, user_name)


def test_safe_child_rejects_blank_name(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="file name is required"):
        safe_child_path(tmp_path, " ")


def test_is_inside_root_detects_escape(tmp_path: Path) -> None:
    outside = tmp_path.parent / "outside.txt"

    assert is_inside_root(tmp_path, tmp_path / "safe.txt") is True
    assert is_inside_root(tmp_path, outside) is False


def test_extension_bucket_handles_common_edge_cases(tmp_path: Path) -> None:
    folder = tmp_path / "folder"
    folder.mkdir()
    hidden = tmp_path / ".env"
    hidden.write_text("fake=true\n", encoding="utf-8")
    plain = tmp_path / "README"
    plain.write_text("notes\n", encoding="utf-8")
    csv_file = tmp_path / "Tickets.CSV"
    csv_file.write_text("ticket_id\n", encoding="utf-8")

    assert extension_bucket(folder) == "folders"
    assert extension_bucket(hidden) == "hidden"
    assert extension_bucket(plain) == "no-extension"
    assert extension_bucket(csv_file) == "csv"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

This example treats path handling as a rule that deserves direct tests. The organizer logic can use these small helpers instead of repeating risky path checks everywhere.

## ⚠️ Common Mistakes

- Assuming `root / user_input` is safe without checking the input.
- Forgetting that Windows and POSIX path separators differ.
- Treating directories as if they were ordinary files.
- Sorting hidden files into normal document categories.
- Testing only common filenames like `report.txt`.

## 💡 Reminder

Path safety is not an advanced topic. It appears as soon as a program accepts filenames.

## 🧼 Clean-Code Lens

- Validate user-supplied names before joining paths.
- Keep boundary checks in small helper functions.
- Test both accepted and rejected examples.
- Avoid printing full local paths in beginner-facing messages.
- Treat overwrite and escape prevention as correctness requirements.

## 🧪 Practice Tasks

1. Add a test for uppercase `.PDF` extension handling.
2. Add a test for a filename with spaces that should still be accepted.
3. Add a rule that rejects reserved output folder names such as `"organized"`.
4. Add a test for a dotfile that also has a suffix, such as `.profile`.
5. Write a review note explaining why path-boundary tests belong in a security review.

## ✅ Knowledge Check

1. What does an edge case mean in a file tool?
2. Why can `../outside.txt` be dangerous?
3. Why does `safe_child_path()` reject path separators?
4. Why are directories handled separately?
5. What does `Path.resolve()` help compare?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: PDF suffix, spaces, reserved folder, dotfile case
  REVIEW: boundary as security
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: unusual input, traversal, name-only rule, destructive folder moves, resolved absolute paths
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: os.path](https://docs.python.org/3.14/library/os.path.html)
- [Official pytest documentation: parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html)

## 🧭 Takeaways

- Edge-case tests protect realistic failures, not trivia.
- Path-boundary tests are part of security hygiene.
- Helpers for filename and extension rules make file tools easier to review.
- A tested file program should prove where it will and will not write.
