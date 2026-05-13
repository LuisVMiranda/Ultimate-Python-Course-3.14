# Isolated Project Setup Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a safe starter folder for an isolated Python project.
- Generate setup documentation without executing package installs.
- Validate dependency text for beginner-level safety issues.
- Keep generated files inside a controlled project area.
- Test setup-scaffold behavior with deterministic `unittest` checks.

## 🧠 Layman Explanation

This capstone is like preparing a clean desk for a new project. You are not building the whole application yet. You are making the project easy to start, easy to recreate, and hard to confuse with another project.

> Key mental model: a professional setup scaffold tells the next developer exactly how to rebuild the environment.

## 🌍 Why This Matters

Packaging work begins before publishing. A project that cannot explain its Python version, environment folder, install command, verification command, and dependency intent is not ready to become a package. This capstone creates that foundation while staying local-only and safe.

| Capstone Piece | What It Teaches | Safety Boundary |
|---|---|---|
| `requirements.txt` | Dependency intent | No private URLs, tokens, or local paths |
| `.gitignore` | Disposable environment boundary | `.venv/` is not committed |
| `SETUP.md` | Recreate steps | Commands are documented, not auto-executed |
| `setup-check.json` | Reviewable evidence | Generated under `generated/` only |
| Tests | Deterministic confidence | No live package installs |

## 📚 Concept Walkthrough

The scaffold will create this local folder:

```text
generated/month01-packaging-setup/text_reporter_setup/
  .gitignore
  SETUP.md
  requirements.txt
  setup-check.json
```

The program writes setup instructions and validates requirement text. It does not create a real `.venv` or install packages because beginner course examples should not mutate the learner's machine more than necessary.

## 💻 Code Example: Complete Capstone

Save this as `isolated_project_setup.py`. Run the demo with `python isolated_project_setup.py`. Run tests with `python isolated_project_setup.py --test`.

```python
from __future__ import annotations

import argparse
import json
import re
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


GENERATED_ROOT = Path("generated/month01-packaging-setup")
PROJECT_NAME_PATTERN = re.compile(r"^[a-z][a-z0-9_]{2,40}$")
RISKY_REQUIREMENT_FRAGMENTS = ("http://", "https://", "file:", "${", "%", "\\Users\\", "/home/", "token", "password")


@dataclass(frozen=True)
class SetupPlan:
    project_name: str
    python_version: str
    requirements: tuple[str, ...]
    create_environment_command: str
    install_command: str
    verify_command: str
    safety_notes: tuple[str, ...]


def validate_project_name(project_name: str) -> str:
    if not PROJECT_NAME_PATTERN.fullmatch(project_name):
        raise ValueError("project_name must be lowercase snake_case and start with a letter")
    return project_name


def safe_output_dir(project_name: str) -> Path:
    validate_project_name(project_name)
    root = GENERATED_ROOT.resolve()
    output_dir = (GENERATED_ROOT / project_name).resolve()
    if output_dir != root and root not in output_dir.parents:
        raise ValueError("output directory must stay under generated/month01-packaging-setup")
    return output_dir


def clean_requirements(text: str) -> tuple[str, ...]:
    requirements: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        lowered = line.lower()
        if any(fragment.lower() in lowered for fragment in RISKY_REQUIREMENT_FRAGMENTS):
            raise ValueError(f"unsafe requirement line: {line}")
        if line.startswith(("-r ", "--requirement", "-c ", "--constraint", "-e ", "--editable")):
            raise ValueError("advanced requirement indirection is outside this beginner capstone")
        requirements.append(line)
    if not requirements:
        raise ValueError("at least one direct requirement is needed")
    return tuple(requirements)


def build_setup_plan(project_name: str, requirements_text: str) -> SetupPlan:
    safe_name = validate_project_name(project_name)
    requirements = clean_requirements(requirements_text)
    return SetupPlan(
        project_name=safe_name,
        python_version="Python 3.14",
        requirements=requirements,
        create_environment_command="py -3.14 -m venv .venv",
        install_command="python -m pip install -r requirements.txt",
        verify_command="python -c \"import sys; print(sys.executable)\"",
        safety_notes=(
            "Keep .venv out of source control.",
            "Run install commands only after reviewing requirements.txt.",
            "Do not store secrets, private package indexes, or local user paths in setup files.",
        ),
    )


def render_setup_markdown(plan: SetupPlan) -> str:
    requirement_lines = "\n".join(f"- `{requirement}`" for requirement in plan.requirements)
    safety_lines = "\n".join(f"- {note}" for note in plan.safety_notes)
    return f"""# Setup: {plan.project_name}

## Python Version

Use {plan.python_version}.

## Create The Environment

~~~powershell
{plan.create_environment_command}
~~~

## Install Dependencies

Review `requirements.txt`, then run:

~~~powershell
{plan.install_command}
~~~

## Verify The Interpreter

~~~powershell
{plan.verify_command}
~~~

## Direct Requirements

{requirement_lines}

## Safety Notes

{safety_lines}
"""


def write_scaffold(plan: SetupPlan) -> Path:
    output_dir = safe_output_dir(plan.project_name)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / ".gitignore").write_text(".venv/\n__pycache__/\n*.pyc\n", encoding="utf-8")
    (output_dir / "requirements.txt").write_text("\n".join(plan.requirements) + "\n", encoding="utf-8")
    (output_dir / "SETUP.md").write_text(render_setup_markdown(plan), encoding="utf-8")
    (output_dir / "setup-check.json").write_text(json.dumps(asdict(plan), indent=2), encoding="utf-8")
    return output_dir


def run_demo(project_name: str) -> Path:
    requirements_text = """
    rich>=13,<14
    requests>=2.32,<3
    """
    plan = build_setup_plan(project_name, requirements_text)
    return write_scaffold(plan)


class SetupCapstoneTests(unittest.TestCase):
    def test_rejects_unsafe_project_name(self) -> None:
        with self.assertRaises(ValueError):
            validate_project_name("../escape")

    def test_cleans_requirement_text(self) -> None:
        text = """
        # direct dependencies
        rich>=13,<14
        requests>=2.32,<3
        """
        self.assertEqual(clean_requirements(text), ("rich>=13,<14", "requests>=2.32,<3"))

    def test_rejects_private_requirement_url(self) -> None:
        with self.assertRaises(ValueError):
            clean_requirements("tool @ https://token@example.invalid/private.whl")

    def test_build_setup_plan_contains_safe_commands(self) -> None:
        plan = build_setup_plan("text_reporter_setup", "rich>=13,<14")
        self.assertIn("venv", plan.create_environment_command)
        self.assertEqual(plan.install_command, "python -m pip install -r requirements.txt")

    def test_safe_output_dir_stays_under_generated_root(self) -> None:
        output_dir = safe_output_dir("text_reporter_setup")
        self.assertIn("generated", output_dir.parts)
        self.assertEqual(output_dir.name, "text_reporter_setup")

    def test_render_setup_markdown_mentions_requirements_review(self) -> None:
        plan = build_setup_plan("text_reporter_setup", "rich>=13,<14")
        rendered = render_setup_markdown(plan)
        self.assertIn("Review `requirements.txt`", rendered)
        self.assertIn("Keep .venv out of source control.", rendered)

    def test_write_scaffold_creates_expected_files(self) -> None:
        plan = build_setup_plan("text_reporter_setup", "rich>=13,<14")
        output_dir = write_scaffold(plan)
        self.assertTrue((output_dir / ".gitignore").exists())
        self.assertTrue((output_dir / "requirements.txt").exists())
        self.assertTrue((output_dir / "SETUP.md").exists())
        self.assertTrue((output_dir / "setup-check.json").exists())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create a local isolated-project setup scaffold.")
    parser.add_argument("--project-name", default="text_reporter_setup")
    parser.add_argument("--test", action="store_true", help="run deterministic capstone tests")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.test:
        program = unittest.main(argv=["isolated-project-setup-tests"], exit=False)
        if not program.result.wasSuccessful():
            raise SystemExit(1)
        return
    output_dir = run_demo(args.project_name)
    print(f"Wrote setup scaffold to {output_dir}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Letting a scaffold generator write outside the intended project area.
- Treating generated setup notes as a substitute for dependency review.
- Auto-installing packages in a beginner capstone without asking the learner to inspect the requirements.
- Allowing private URLs, tokens, or local paths in shared requirements.
- Forgetting tests for path boundaries and unsafe input.

## 💡 Reminder

This capstone prepares the setup contract. It records safe commands; it does not secretly run them.

## 🧼 Clean-Code Lens

- Keep validation separate from file writing.
- Use dataclasses for structured setup data.
- Keep generated artifacts under a predictable `generated/` path.
- Reject unsafe project names and risky requirement fragments.
- Test behavior without relying on network access or installed third-party packages.

## 🧪 Practice Tasks

1. Add a second safe requirement to the default demo.
2. Add a `README.md` file to the generated scaffold.
3. Add a test that rejects an uppercase project name.
4. Add a setup note explaining how to deactivate the environment.
5. Explain why the capstone writes commands instead of running installs.

## ✅ Knowledge Check

1. What files does the scaffold create?
2. Why does the capstone reject private URLs in requirements?
3. Why is `.venv/` written into `.gitignore`?
4. Why does the capstone validate output paths?
5. What makes the tests deterministic?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: gitignore requirements setup json, no credential leak, disposable environment, generated path boundary, no network install
  WATCH: capstone documents setup rather than executing package management
END

PRACTICE
BEGIN
  ADD: requirement line, README output, uppercase rejection, deactivate note, install-safety explanation
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `venv`](https://docs.python.org/3.14/library/venv.html)
- [Official Python 3.14 documentation: `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python Packaging User Guide: Installing Packages](https://packaging.python.org/en/latest/tutorials/installing-packages/)
- [pip documentation: Requirements File Format](https://pip.pypa.io/en/stable/reference/requirements-file-format/)

## 🧭 Takeaways

- A setup scaffold is the first packaging habit.
- Safe dependency text avoids secrets, private URLs, and local machine paths.
- Generated files should stay inside controlled project folders.
- Tests can verify setup behavior without installing packages.
- A strong Month 01 capstone makes later packaging work easier.
