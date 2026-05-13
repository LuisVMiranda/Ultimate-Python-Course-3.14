# 05 - Testing Container Projects Without Touching Production

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why container projects need tests before builds and deploys.
- Inspect generated project files with Python.
- Check for common Dockerfile and `.dockerignore` mistakes.
- Keep test fixtures local and synthetic.
- Separate static checks from runtime checks.

## 🧠 Layman Explanation

Testing a container project is like checking a moving box before the truck arrives. You can verify the label, the fragile sticker, the inventory list, and whether private items were left inside. You do not need to drive the truck to production to discover that the box has the wrong address.

Static checks inspect files. Runtime checks start a service and ask it questions. Both are useful, but static checks are cheaper and safer to run first.

> Mental model: inspect the package before you ship it.

## 🌍 Why This Matters

Professional teams run many checks before a container reaches a shared environment:

| Check Type | Example | What It Catches |
|---|---|---|
| File presence | `Dockerfile`, `.dockerignore`, `src/app.py` | Missing project pieces |
| Text policy | `USER appuser`, no `COPY . .` | Unsafe build patterns |
| Ignore policy | `.env`, `.venv`, caches | Private or bulky context files |
| Service contract | `/health` JSON | Broken local endpoint |
| Handoff docs | build/run/stop notes | Teammate usability gaps |

This lesson focuses on static checks because they are reliable in a teaching environment without a Docker daemon.

## 📚 Concept Walkthrough

| Test Boundary | Safe Input | Unsafe Shortcut |
|---|---|---|
| Project file checks | Temporary fixture folder | Real production checkout mutation |
| Dockerfile checks | Text search and small parser rules | Assuming Docker build catches everything |
| Ignore checks | Required pattern set | Trusting memory |
| Runtime checks | Local ephemeral ports | Shared staging service |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import shutil
import unittest


REQUIRED_FILES = ("Dockerfile", ".dockerignore", "src/app.py", "README.md")
REQUIRED_IGNORE_PATTERNS = {".env", ".venv", "__pycache__", ".git", "*.pem", "*.key"}


@dataclass(frozen=True)
class ProjectReview:
    missing_files: tuple[str, ...]
    dockerfile_issues: tuple[str, ...]
    ignore_issues: tuple[str, ...]

    @property
    def passed(self) -> bool:
        return not self.missing_files and not self.dockerfile_issues and not self.ignore_issues


def read_required_text(root: Path, relative_path: str) -> str:
    path = root / relative_path
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def review_dockerfile(text: str) -> tuple[str, ...]:
    issues: list[str] = []
    if "FROM python:" not in text:
        issues.append("Dockerfile should use an explicit Python base image")
    if "USER appuser" not in text:
        issues.append("Dockerfile should switch to appuser")
    if "COPY . ." in text:
        issues.append("Dockerfile should not copy the whole context")
    if "CMD [" not in text:
        issues.append("Dockerfile should use JSON-array CMD")
    return tuple(issues)


def review_dockerignore(text: str) -> tuple[str, ...]:
    present = {line.strip() for line in text.splitlines() if line.strip() and not line.startswith("#")}
    missing = sorted(REQUIRED_IGNORE_PATTERNS - present)
    return tuple(f"missing ignore pattern: {pattern}" for pattern in missing)


def review_project(root: Path) -> ProjectReview:
    missing = tuple(relative for relative in REQUIRED_FILES if not (root / relative).exists())
    dockerfile_text = read_required_text(root, "Dockerfile")
    dockerignore_text = read_required_text(root, ".dockerignore")
    return ProjectReview(
        missing_files=missing,
        dockerfile_issues=review_dockerfile(dockerfile_text),
        ignore_issues=review_dockerignore(dockerignore_text),
    )


class ContainerProjectReviewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path("container-project-review-lab").resolve()
        if self.root.exists():
            shutil.rmtree(self.root)
        self.root.mkdir()

    def tearDown(self) -> None:
        if self.root.exists():
            shutil.rmtree(self.root)

    def test_complete_fixture_passes_static_review(self) -> None:
        (self.root / "src").mkdir()
        (self.root / "src" / "app.py").write_text("print('ok')\n", encoding="utf-8")
        (self.root / "README.md").write_text("# Demo\n", encoding="utf-8")
        (self.root / "Dockerfile").write_text(
            "FROM python:3.14-slim\nUSER appuser\nCOPY src ./src\nCMD [\"python\", \"-m\", \"src.app\"]\n",
            encoding="utf-8",
        )
        (self.root / ".dockerignore").write_text(
            ".env\n.venv\n__pycache__\n.git\n*.pem\n*.key\n",
            encoding="utf-8",
        )
        self.assertTrue(review_project(self.root).passed)

    def test_risky_fixture_reports_issues(self) -> None:
        (self.root / "Dockerfile").write_text("FROM python:3.14-slim\nCOPY . .\nCMD python app.py\n", encoding="utf-8")
        (self.root / ".dockerignore").write_text(".venv\n", encoding="utf-8")
        review = review_project(self.root)
        self.assertFalse(review.passed)
        self.assertIn("src/app.py", review.missing_files)
        self.assertTrue(any("whole context" in issue for issue in review.dockerfile_issues))
        self.assertTrue(any(".env" in issue for issue in review.ignore_issues))


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

| Mistake | Consequence | Better Choice |
|---|---|---|
| Only testing after deployment | Slow feedback and higher risk. | Run local static checks first. |
| Mutating real project files in tests | Hard-to-clean side effects. | Use temporary directories. |
| Treating static checks as enough | Service may still fail at runtime. | Pair static checks with local health tests. |
| Checking for secrets by reading secret contents | Creates a new exposure. | Check names and ignore patterns. |

## 💡 Reminder

Static tests do not replace Docker builds, but they catch many mistakes before a build or deployment can do damage.

## 🧼 Clean-Code Lens

- Keep fixture projects tiny.
- Return structured review results.
- Test both passing and failing projects.
- Avoid reading private files.
- Make review messages specific enough for a teammate to fix.

## 🧪 Practice Tasks

1. Add `compose.yaml` to `REQUIRED_FILES`.
2. Add a Dockerfile rule that requires `PYTHONUNBUFFERED=1`.
3. Add a test that proves comments in `.dockerignore` are ignored.

## ✅ Knowledge Check

1. What is the difference between a static check and a runtime check?
2. Why should tests use temporary fixture folders?
3. Why is `COPY . .` risky in this beginner project?
4. Why does `.dockerignore` need tests?
5. What should happen when a required project file is missing?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: required file tuple, fixture update, missing-file test
END

TASK 2
BEGIN
  CONSIDER: Dockerfile text search, issue message, passing fixture
END

TASK 3
BEGIN
  CONSIDER: line filtering, startswith #, required pattern remains present
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: file inspection, live behavior, isolated fixtures, context privacy, explicit report
END
```

## 🔗 Resources

- [Python 3.14 pathlib documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 shutil documentation](https://docs.python.org/3.14/library/shutil.html)
- [Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [Docker Docs: Building images](https://docs.docker.com/get-started/docker-concepts/building-images/)

## 🧭 Takeaways

- Container project files deserve tests.
- Static checks catch missing files, unsafe Dockerfile patterns, and weak ignore rules early.
- Temporary fixtures keep tests isolated.
- Runtime checks still matter, but static checks are the first quality gate.
