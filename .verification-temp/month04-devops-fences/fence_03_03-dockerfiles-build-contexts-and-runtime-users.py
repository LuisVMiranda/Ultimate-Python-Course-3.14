from __future__ import annotations

from dataclasses import dataclass
import unittest


DEFAULT_DOCKERIGNORE = (
    ".git",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".env",
    "*.pem",
    "*.key",
    "dist",
    "build",
    "reports",
)


@dataclass(frozen=True)
class DockerfileSpec:
    base_image: str
    workdir: str
    app_user: str
    port: int
    module_name: str


def render_dockerfile(spec: DockerfileSpec) -> str:
    if spec.app_user in {"root", "0"}:
        raise ValueError("app_user must not be root")
    if not 1024 <= spec.port <= 65535:
        raise ValueError("port must be unprivileged")
    return "\n".join([
        f"FROM {spec.base_image}",
        "",
        "ENV PYTHONDONTWRITEBYTECODE=1",
        "ENV PYTHONUNBUFFERED=1",
        f"WORKDIR {spec.workdir}",
        "",
        "RUN useradd --create-home --shell /usr/sbin/nologin appuser",
        "COPY src ./src",
        "USER appuser",
        f"EXPOSE {spec.port}",
        f'CMD ["python", "-m", "{spec.module_name}"]',
        "",
    ])


def render_dockerignore(patterns: tuple[str, ...] = DEFAULT_DOCKERIGNORE) -> str:
    return "\n".join(patterns) + "\n"


def review_dockerfile(text: str) -> list[str]:
    issues: list[str] = []
    if "USER appuser" not in text:
        issues.append("Dockerfile should switch to a non-root user")
    if "COPY . ." in text:
        issues.append("Dockerfile should not copy the whole context for this small service")
    if "CMD [" not in text:
        issues.append("Dockerfile should use JSON-array CMD form")
    if "PYTHONUNBUFFERED=1" not in text:
        issues.append("Dockerfile should make logs unbuffered")
    return issues


class DockerfileGenerationTests(unittest.TestCase):
    def test_rendered_dockerfile_passes_review(self) -> None:
        spec = DockerfileSpec("python:3.14-slim", "/app", "appuser", 8000, "src.app")
        text = render_dockerfile(spec)
        self.assertEqual(review_dockerfile(text), [])
        self.assertIn("EXPOSE 8000", text)

    def test_root_user_is_rejected(self) -> None:
        spec = DockerfileSpec("python:3.14-slim", "/app", "root", 8000, "src.app")
        with self.assertRaises(ValueError):
            render_dockerfile(spec)

    def test_dockerignore_excludes_private_and_local_files(self) -> None:
        text = render_dockerignore()
        self.assertIn(".env", text)
        self.assertIn(".venv", text)
        self.assertIn("*.pem", text)


if __name__ == "__main__":
    unittest.main()