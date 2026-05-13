from __future__ import annotations

from dataclasses import dataclass
import unittest


SECRET_HINTS = ("secret", "token", "password", "credential", ".env")
LOCAL_ONLY_NAMES = {".venv", "__pycache__", ".pytest_cache", ".git", "dist", "build"}


@dataclass(frozen=True)
class ContainerPlan:
    project_name: str
    base_image: str
    service_port: int
    build_context_files: tuple[str, ...]
    runtime_user: str
    startup_command: tuple[str, ...]


def find_build_context_risks(files: tuple[str, ...]) -> list[str]:
    risks: list[str] = []
    for file_name in files:
        lowered = file_name.lower()
        if any(part in LOCAL_ONLY_NAMES for part in lowered.split("/")):
            risks.append(f"local-only file should be ignored: {file_name}")
        if any(hint in lowered for hint in SECRET_HINTS):
            risks.append(f"secret-looking file should not enter build context: {file_name}")
    return risks


def validate_container_plan(plan: ContainerPlan) -> list[str]:
    issues: list[str] = []
    if not plan.project_name.replace("-", "").replace("_", "").isalnum():
        issues.append("project name should use simple letters, numbers, hyphens, or underscores")
    if not 1024 <= plan.service_port <= 65535:
        issues.append("service port should be an unprivileged TCP port")
    if plan.runtime_user in {"root", "0"}:
        issues.append("runtime user should not be root for this beginner service")
    if not plan.startup_command:
        issues.append("startup command is required")
    issues.extend(find_build_context_risks(plan.build_context_files))
    return issues


class ContainerPlanTests(unittest.TestCase):
    def test_safe_plan_has_no_issues(self) -> None:
        plan = ContainerPlan(
            project_name="health-service",
            base_image="python:3.14-slim",
            service_port=8000,
            build_context_files=("src/app.py", "Dockerfile", ".dockerignore"),
            runtime_user="appuser",
            startup_command=("python", "-m", "src.app"),
        )
        self.assertEqual(validate_container_plan(plan), [])

    def test_risky_context_is_flagged(self) -> None:
        plan = ContainerPlan(
            project_name="health-service",
            base_image="python:3.14-slim",
            service_port=80,
            build_context_files=("src/app.py", ".env", ".venv/bin/python"),
            runtime_user="root",
            startup_command=("python", "-m", "src.app"),
        )
        issues = validate_container_plan(plan)
        self.assertTrue(any("secret-looking" in issue for issue in issues))
        self.assertTrue(any("local-only" in issue for issue in issues))
        self.assertTrue(any("root" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()