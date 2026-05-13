# 06 - Containerized Python App Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Generate a small container-ready Python service project.
- Include Dockerfile, `.dockerignore`, compose-style config, app code, and handoff notes.
- Validate generated files with tests.
- Explain the safety decisions in the project.
- Prepare a teammate-friendly local service handoff.

## 🧠 Layman Explanation

The capstone is a boxed-up mini service. The Python app is the item, the Dockerfile is the packing recipe, `.dockerignore` keeps private junk out of the box, `compose.yaml` gives a local run shape, and the README tells a teammate how to use it.

You are not trying to build a giant platform. You are creating a small, reviewable service package that proves you understand runtime contracts.

> Mental model: a container-ready project is code plus the instructions needed to run it predictably.

## 🌍 Why This Matters

Junior DevOps work often includes preparing internal tools for teammates. A good handoff answers:

- What starts the service?
- Which port should I use?
- What health endpoint proves it answered?
- What files are intentionally excluded from the image context?
- How do I stop it?
- What safety decisions were made?

This capstone keeps the workflow local and fake-service-based. It does not ask learners to push images, handle real credentials, or deploy to production.

## 📚 Capstone Design

| File | Purpose | Safety Choice |
|---|---|---|
| `src/app.py` | Standard-library HTTP service | Minimal `/health`, no secrets |
| `Dockerfile` | Image recipe | Non-root user, JSON-array `CMD` |
| `.dockerignore` | Build context filter | Excludes secrets, caches, VCS, reports |
| `compose.yaml` | Local service contract | Explicit port mapping |
| `README.md` | Handoff instructions | Build, run, test, stop, inspect |
| `tests/test_project_contract.py` | Static contract tests | No Docker daemon required |

## 💻 Code Example

This capstone generator writes a complete fixture project and validates it. In real work, you would adapt the generated files into a repository and then run Docker locally as a separate verification step.

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import shutil
import textwrap
import unittest


@dataclass(frozen=True)
class CapstoneSpec:
    service_name: str = "container-health-service"
    image_name: str = "container-health-service:local"
    container_port: int = 8000
    host_port: int = 8080


def render_app_py(spec: CapstoneSpec) -> str:
    return textwrap.dedent(f'''
        from __future__ import annotations

        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        import json
        import os


        SERVICE_NAME = {spec.service_name!r}


        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                if self.path != "/health":
                    self.send_response(404)
                    self.end_headers()
                    self.wfile.write(b"not found\\n")
                    return
                body = json.dumps({{"service": SERVICE_NAME, "status": "ok"}}, sort_keys=True).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:
                return


        def read_port() -> int:
            raw_port = os.environ.get("APP_PORT", "{spec.container_port}")
            port = int(raw_port)
            if not 1024 <= port <= 65535:
                raise ValueError("APP_PORT must be between 1024 and 65535")
            return port


        def main() -> None:
            server = ThreadingHTTPServer(("0.0.0.0", read_port()), Handler)
            server.serve_forever()


        if __name__ == "__main__":
            main()
    ''').strip() + "\n"


def render_dockerfile(spec: CapstoneSpec) -> str:
    return textwrap.dedent(f'''
        FROM python:3.14-slim

        ENV PYTHONDONTWRITEBYTECODE=1
        ENV PYTHONUNBUFFERED=1
        WORKDIR /app

        RUN useradd --create-home --shell /usr/sbin/nologin appuser
        COPY src ./src
        USER appuser
        EXPOSE {spec.container_port}
        CMD ["python", "-m", "src.app"]
    ''').strip() + "\n"


def render_dockerignore() -> str:
    return "\n".join([
        ".git",
        ".venv",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".env",
        "*.pem",
        "*.key",
        "reports",
        "dist",
        "build",
        "",
    ])


def render_compose(spec: CapstoneSpec) -> str:
    return textwrap.dedent(f'''
        services:
          app:
            build:
              context: .
            image: {spec.image_name}
            environment:
              APP_PORT: "{spec.container_port}"
            ports:
              - "{spec.host_port}:{spec.container_port}"
    ''').strip() + "\n"


def render_readme(spec: CapstoneSpec) -> str:
    return textwrap.dedent(f'''
        # {spec.service_name}

        This local service exposes `GET /health` for container practice.

        ## Local commands

        - Build: `docker compose build`
        - Run: `docker compose up`
        - Health: `http://127.0.0.1:{spec.host_port}/health`
        - Stop: `docker compose down`

        ## Safety notes

        - Do not place real secrets in this project.
        - Keep `.env`, keys, caches, reports, and virtual environments out of the build context.
        - The Dockerfile runs as `appuser`, not root.
        - The health endpoint returns only service status.
    ''').strip() + "\n"


def write_capstone_project(root: Path, spec: CapstoneSpec) -> None:
    (root / "src").mkdir(parents=True)
    (root / "tests").mkdir()
    (root / "src" / "__init__.py").write_text("", encoding="utf-8")
    (root / "src" / "app.py").write_text(render_app_py(spec), encoding="utf-8")
    (root / "Dockerfile").write_text(render_dockerfile(spec), encoding="utf-8")
    (root / ".dockerignore").write_text(render_dockerignore(), encoding="utf-8")
    (root / "compose.yaml").write_text(render_compose(spec), encoding="utf-8")
    (root / "README.md").write_text(render_readme(spec), encoding="utf-8")
    (root / "tests" / "test_project_contract.py").write_text("# add runtime tests here\n", encoding="utf-8")


def review_capstone_project(root: Path, spec: CapstoneSpec) -> list[str]:
    issues: list[str] = []
    required = ["src/app.py", "Dockerfile", ".dockerignore", "compose.yaml", "README.md"]
    for relative in required:
        if not (root / relative).exists():
            issues.append(f"missing required file: {relative}")
    dockerfile = (root / "Dockerfile").read_text(encoding="utf-8")
    dockerignore = (root / ".dockerignore").read_text(encoding="utf-8")
    compose = (root / "compose.yaml").read_text(encoding="utf-8")
    readme = (root / "README.md").read_text(encoding="utf-8")
    if "USER appuser" not in dockerfile:
        issues.append("Dockerfile must switch to appuser")
    if "COPY . ." in dockerfile:
        issues.append("Dockerfile must avoid copying the whole context")
    for pattern in (".env", ".venv", "*.pem", "*.key"):
        if pattern not in dockerignore:
            issues.append(f".dockerignore missing {pattern}")
    if f'"{spec.host_port}:{spec.container_port}"' not in compose:
        issues.append("compose.yaml must document host-to-container port mapping")
    if "/health" not in readme:
        issues.append("README must document health check")
    return issues


class ContainerizedAppCapstoneTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path("containerized-app-capstone-lab").resolve()
        if self.root.exists():
            shutil.rmtree(self.root)
        self.root.mkdir()

    def tearDown(self) -> None:
        if self.root.exists():
            shutil.rmtree(self.root)

    def test_generated_project_passes_contract_review(self) -> None:
        spec = CapstoneSpec()
        write_capstone_project(self.root, spec)
        self.assertEqual(review_capstone_project(self.root, spec), [])

    def test_review_finds_missing_ignore_pattern(self) -> None:
        spec = CapstoneSpec()
        write_capstone_project(self.root, spec)
        (self.root / ".dockerignore").write_text(".venv\n", encoding="utf-8")
        issues = review_capstone_project(self.root, spec)
        self.assertTrue(any(".env" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

| Mistake | Consequence | Better Choice |
|---|---|---|
| Treating generated files as automatically production-ready | Missing security and operations review. | Use them as a learning baseline. |
| Omitting stop instructions | Teammates leave services running. | Document `docker compose down`. |
| Publishing local images too early | Private or unstable artifacts spread. | Review, test, and tag intentionally. |
| Putting secrets in README examples | Secrets get copied into history. | Use placeholders and explain runtime secret handling. |

## 💡 Reminder

The capstone proves project structure, safety intent, and service contract. A real deployment still needs image scanning, dependency review, registry policy, resource limits, observability, and environment-specific approval.

## 🧼 Clean-Code Lens

- Generate deterministic project files.
- Keep service code minimal and testable.
- Keep Dockerfile and compose contracts aligned.
- Review project files before builds.
- Write handoff notes for another human, not just for yourself.

## 🧪 Practice Tasks

1. Add a generated `Makefile` or `taskfile` with build, run, health, and stop commands.
2. Add a static review rule requiring `PYTHONUNBUFFERED=1`.
3. Add an `APP_ENV` variable to the app and document allowed values.

## ✅ Knowledge Check

1. Which files make this project container-ready?
2. Why does the Dockerfile copy `src` instead of the whole folder?
3. Why does the README include stop instructions?
4. What does the capstone test without running Docker?
5. What extra checks would a real team need before production?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: build, up, health URL, down, no secrets
END

TASK 2
BEGIN
  CONSIDER: Dockerfile text, review issue, passing fixture update
END

TASK 3
BEGIN
  CONSIDER: environment variable, allowed set, health payload, README note
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: app, Dockerfile, dockerignore, compose, README, context control, cleanup, static contract, production gates
END
```

## 🔗 Resources

- [Python 3.14 http.server documentation](https://docs.python.org/3.14/library/http.server.html)
- [Python 3.14 pathlib documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 shutil documentation](https://docs.python.org/3.14/library/shutil.html)
- [Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [Docker Docs: Containerize a Python application](https://docs.docker.com/guides/python/containerize/)
- [Docker Docs: Build, tag, and publish an image](https://docs.docker.com/get-started/docker-concepts/building-images/build-tag-and-publish-an-image/)

## 🧭 Takeaways

- A container-ready Python app includes code, build files, local service contracts, tests, and handoff notes.
- Static review catches many project mistakes without production access.
- `.dockerignore` is part of the security model.
- The capstone is a foundation for later CI/CD and deployment lessons.
