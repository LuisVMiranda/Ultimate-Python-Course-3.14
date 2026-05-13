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