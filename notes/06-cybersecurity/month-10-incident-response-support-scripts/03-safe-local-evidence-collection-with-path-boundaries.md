# 03 - Safe Local Evidence Collection with Path Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why evidence collection needs path boundaries.
- Reject files outside an approved training workspace.
- Apply suffix allowlists, skip directories, and file-size limits.
- Collect local fixture files without live system probing.
- Design predictable collection rules for tests and reviews.

## 🧠 Layman Explanation

Path boundaries are a fence around the practice area. If a learner is told to inspect one training folder, the script should stay inside that folder even if someone passes `..`, an absolute path, or a shortcut to somewhere else.

This is not just tidy programming. It protects privacy and keeps the exercise authorized.

> Mental model: a collection script should be better at saying "outside scope" than at grabbing extra data.

## 🌍 Why This Matters

Incident support scripts often run during stressful moments. Stress is exactly when guardrails matter most. A script that accepts any path can accidentally collect personal files, secrets, unrelated logs, or privileged system data.

Professional tools use explicit roots, allowlists, limits, and logs. Beginner tools should model the same habits at a smaller scale.

## 📚 Concept Walkthrough

| Guardrail | Plain Meaning | Failure It Prevents |
|---|---|---|
| Approved root | The only folder the script may read | Unauthorized collection |
| Relative path | A path described from the approved root | Leaking machine-specific paths |
| Suffix allowlist | Only expected file types | Binary dumps and unrelated files |
| Size limit | Maximum bytes per file | Memory waste and huge accidental reads |
| Skip directories | Folders never scanned | Repositories, caches, dependencies |

## 💻 Code Example

```python
from __future__ import annotations

from pathlib import Path


ALLOWED_SUFFIXES = {".log", ".txt", ".json", ".csv", ".md"}
SKIP_DIRS = {".git", ".venv", "__pycache__", "node_modules"}
MAX_BYTES = 20_000


def workspace_temp_base() -> Path:
    base = Path.cwd() / ".verification-temp" / "month10-lesson03"
    base.mkdir(parents=True, exist_ok=True)
    return base


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("candidate path is outside the approved collection root")
    return resolved_candidate


def is_collectable(path: Path) -> bool:
    if not path.is_file():
        return False
    if any(part in SKIP_DIRS for part in path.parts):
        return False
    if path.suffix.lower() not in ALLOWED_SUFFIXES:
        return False
    return path.stat().st_size <= MAX_BYTES


def collectable_files(root: Path) -> list[Path]:
    root = root.resolve()
    files: list[Path] = []
    for path in root.rglob("*"):
        path = ensure_inside(root, path)
        if is_collectable(path):
            files.append(path.relative_to(root))
    return sorted(files)


def main() -> None:
    root = workspace_temp_base() / "case"
    root.mkdir(parents=True, exist_ok=True)
    (root / "auth.log").write_text("failed login for training-user\n", encoding="utf-8")
    (root / "memory.bin").write_bytes(b"\x00\x01not collected")
    print([str(path) for path in collectable_files(root)])


if __name__ == "__main__":
    main()
```

The collector returns relative paths. That keeps reports portable and avoids exposing full local filesystem paths.

## ⚠️ Common Mistakes

- Using string prefix checks instead of resolved path checks.
- Scanning hidden dependency folders because they happen to contain text files.
- Reading entire files before checking size.
- Reporting absolute local paths in broad handoff documents.
- Adding more allowed suffixes without explaining why responders need them.

## 💡 Reminder

Scope is enforced by code, not by hope. Resolve paths and reject anything outside the approved root.

## 🧼 Clean-Code Lens

- Keep boundary checks separate from collection rules.
- Store allowlists as visible constants.
- Return relative paths for reports and tests.
- Check metadata before reading content.
- Prefer small, deterministic collectors over broad recursive scanners.

## 🧪 Practice Tasks

1. Add `.yaml` to the allowlist and explain the incident scenario that needs it.
2. Add a `max_files` limit to stop collection after a fixed number of files.
3. Write a test case for a skipped `.git` directory.
4. Change the collector to return both relative path and byte size.
5. Explain why full machine paths may reveal private information.

## ✅ Knowledge Check

1. Why is `Path.resolve()` useful for boundary checks?
2. Why should a script check file size before reading content?
3. What is the risk of scanning dependency directories?
4. Why are relative paths safer in reports?
5. What should happen when a requested file is outside scope?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: dot-dot, symlink awareness, absolute comparison, real location
END

QUESTION 2
BEGIN
  CONSIDER: memory, performance, accidental dumps, predictable limits
END

QUESTION 3
BEGIN
  CONSIDER: volume, irrelevant files, secrets, third-party code
END

QUESTION 4
BEGIN
  CONSIDER: privacy, portability, machine names, user folders
END

QUESTION 5
BEGIN
  CONSIDER: reject, report clear error, no partial read, preserve trust
END
```

## 🔗 Resources

- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `os.path`](https://docs.python.org/3.14/library/os.path.html)
- [Python 3.14 `stat`](https://docs.python.org/3.14/library/stat.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 🧭 Takeaways

- Path boundaries are security controls.
- All collection rules should be explicit and testable.
- Reports should avoid leaking local machine details.
- A small allowlist is easier to defend than a broad scan.
