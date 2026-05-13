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