# 01 - Container Mental Models, Images, And Local Services

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain containers in plain language.
- Distinguish source code, build context, image, container, and local service.
- Describe why containers help DevOps teams reproduce runtime behavior.
- Identify what containers do not solve by themselves.
- Model container metadata with Python data classes.

## 🧠 Layman Explanation

A container image is like a packed lunchbox recipe: it says what food goes inside, how it is arranged, and what should happen when you open it. A running container is the actual lunchbox being used at a table. If you change the recipe, you still need to pack a new lunchbox before people see the change.

A local service is a program running on your machine that listens for requests. A container can run that service in a repeatable environment so teammates do not need to guess which files, Python version, environment variables, or startup command were used.

> Mental model: an image is the packaged plan; a container is one running copy of that plan.

## 🌍 Why This Matters

Teams use containers to reduce "works on my machine" failures. A Python service may behave differently if one developer uses a different working directory, missing environment variable, old dependency, or accidental local file. A container project makes runtime assumptions visible.

Containers also introduce new risks:

| Concern | Why It Matters | Professional Habit |
|---|---|---|
| Build context | The builder can see files in the chosen folder. | Ignore secrets, caches, and local output. |
| Base image | It supplies the operating system and Python runtime. | Pin intentionally and update deliberately. |
| Ports | Local requests need a clear route to the service. | Document container and host ports. |
| Runtime user | Root containers increase blast radius. | Prefer non-root runtime users where practical. |
| Logs | Services need inspectable behavior. | Write useful stdout/stderr logs without secrets. |

## 📚 Concept Walkthrough

| Term | Plain Meaning | DevOps Meaning |
|---|---|---|
| Source code | Your project files | Inputs you want to package |
| Build context | Folder sent to the image builder | Must exclude private and bulky files |
| Image | Packaged filesystem plus startup instructions | Reusable artifact |
| Container | Running instance of an image | A process with isolated filesystem view |
| Local service | Program listening on localhost | Useful for development checks |
| Health check | Small status request | Confirms the service can answer safely |

Containers are not magic sandboxes. They help isolate and package processes, but they still need least privilege, patched base images, secret handling, resource limits, and review.

## 💻 Code Example

This example models container planning decisions as structured data. It does not run Docker; it teaches the vocabulary and validates obvious project risks.

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Consequence | Better Choice |
|---|---|---|
| Saying "Docker fixes deployment" | Hides config, security, and runtime work. | Say containers make runtime assumptions explicit. |
| Sending the whole project folder into the image | Secrets and caches may be copied. | Maintain `.dockerignore`. |
| Running as root by habit | Increases damage if the app is compromised. | Create a dedicated runtime user. |
| Treating ports as automatic | The app may run but be unreachable. | Document internal and host ports. |

## 💡 Reminder

A container is one process packaging strategy, not a replacement for secure configuration, tests, logging, and operations discipline.

## 🧼 Clean-Code Lens

- Store container decisions in explicit project files.
- Keep service startup commands short and reviewable.
- Exclude local-only files before builds.
- Avoid hardcoded secrets in image layers.
- Write tests that inspect generated project files.

## 🧪 Practice Tasks

1. List five files that should usually be ignored by a container build context.
2. Write a `ContainerPlan` for a tiny reporting service on port `8080`.
3. Add one more validation rule that rejects empty base-image names.

## ✅ Knowledge Check

1. What is the difference between an image and a container?
2. Why does build context matter for privacy?
3. Why should a beginner service avoid running as root?
4. What is a local service?
5. What does a health check prove, and what does it not prove?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: .env, .venv, caches, .git, build output
END

TASK 2
BEGIN
  CONSIDER: project name, base image, unprivileged port, appuser, startup command
END

TASK 3
BEGIN
  CONSIDER: strip whitespace, append issue, test empty string
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: packaged plan, running instance, copied files, least privilege, status endpoint limits
END
```

## 🔗 Resources

- [Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)
- [Docker Docs: Python language-specific guide](https://docs.docker.com/guides/python/)
- [Docker Docs: Dockerfile overview](https://docs.docker.com/build/concepts/dockerfile/)

## 🧭 Takeaways

- Images are reusable packages; containers are running instances.
- Build context must be treated as a privacy and size boundary.
- Containers improve repeatability only when configuration, ports, users, logs, and tests are explicit.
- A good container lesson starts with clear vocabulary before commands.
