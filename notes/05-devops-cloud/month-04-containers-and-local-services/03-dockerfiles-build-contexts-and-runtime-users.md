# 03 - Dockerfiles, Build Contexts, And Runtime Users

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a Dockerfile describes.
- Describe why build context and `.dockerignore` are security boundaries.
- Generate a simple Dockerfile for a Python service.
- Check generated container files for beginner safety rules.
- Explain why runtime users matter.

## 🧠 Layman Explanation

A Dockerfile is a recipe card for packing the application. It says which base kitchen to start from, where to put the files, what user should open the lunchbox, and what command starts the service.

The build context is the grocery bag handed to the recipe process. If you put private keys, `.env` files, virtual environments, caches, or reports in that bag, the builder may copy or store things you never meant to package.

> Mental model: `.dockerignore` decides what stays out of the grocery bag before the image recipe starts.

## 🌍 Why This Matters

Container incidents often come from boring oversights:

| Oversight | Risk | Safer Habit |
|---|---|---|
| Copying `.` without ignores | Secrets and caches enter the image context. | Maintain `.dockerignore`. |
| Installing after copying all source | Build cache invalidates too often. | Copy dependency metadata first when dependencies exist. |
| Running as root | Bigger privilege blast radius. | Create and switch to an app user. |
| Using shell-form startup commands | Quoting and signal handling get harder. | Prefer JSON-array command form. |

For this course slice, the Python app uses only the standard library, so the generated Dockerfile does not install third-party packages.

## 📚 Concept Walkthrough

| Dockerfile Idea | Plain Meaning | Beginner-Safe Version |
|---|---|---|
| `FROM` | Starting filesystem and runtime | Python base image chosen intentionally |
| `WORKDIR` | Folder where commands run | `/app` for application files |
| `COPY` | Put project files into the image | Copy only needed source |
| `USER` | Runtime account | Non-root app user |
| `EXPOSE` | Document intended port | Match service port |
| `CMD` | Default startup command | JSON-array Python command |

## 💻 Code Example

This generator creates project file text and checks for basic safety expectations.

```python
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
```

## 🧱 Example Dockerfile Shape

```dockerfile
FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
WORKDIR /app

RUN useradd --create-home --shell /usr/sbin/nologin appuser
COPY src ./src
USER appuser
EXPOSE 8000
CMD ["python", "-m", "src.app"]
```

## ⚠️ Common Mistakes

| Mistake | Consequence | Better Choice |
|---|---|---|
| Putting secrets in `ENV` lines | Secrets can persist in image history. | Provide secrets at runtime through a secret manager or environment. |
| Forgetting `.dockerignore` | Large or private files enter build context. | Review ignore patterns before builds. |
| Copying everything too early | Slow builds and accidental content. | Copy only required app files. |
| Using root because it is simpler | Avoidable privilege risk. | Use a dedicated app user. |

## 💡 Reminder

A Dockerfile should be readable enough that a teammate can explain the base image, copied files, runtime user, port, and startup command in one minute.

## 🧼 Clean-Code Lens

- Generate or review project files with deterministic text.
- Keep Dockerfile instructions in a deliberate order.
- Use comments sparingly when the command is already clear.
- Keep build context small.
- Treat image layers as durable evidence, not scratch space.

## 🧪 Practice Tasks

1. Add `coverage.xml` and `.ruff_cache` to the ignore list.
2. Add a review rule that rejects `ADD` for this beginner project.
3. Change the generated port to `8080` and update the matching test.

## ✅ Knowledge Check

1. What does a Dockerfile describe?
2. Why is `.dockerignore` important?
3. Why should secrets not be baked into images?
4. What does `USER appuser` change?
5. Why is JSON-array `CMD` easier to reason about?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: tuple patterns, newline rendering, test membership
END

TASK 2
BEGIN
  CONSIDER: text search, issue message, beginner COPY rule
END

TASK 3
BEGIN
  CONSIDER: spec port, EXPOSE line, expected text
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: image recipe, context filter, durable layers, least privilege, argument boundaries
END
```

## 🔗 Resources

- [Python 3.14 pathlib documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [Docker Docs: Writing a Dockerfile](https://docs.docker.com/guides/docker-concepts/building-images/writing-a-dockerfile/)
- [Docker Docs: Build context and Dockerfile overview](https://docs.docker.com/build/concepts/dockerfile/)

## 🧭 Takeaways

- A Dockerfile is a runtime recipe that deserves code review.
- Build context is a privacy, size, and reproducibility boundary.
- Non-root runtime users reduce avoidable risk.
- Tests can inspect container project files before anyone runs Docker.
