# Creating And Using `venv`

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Create a project-local virtual environment with Python 3.14.
- Activate a virtual environment on Windows, macOS, or Linux.
- Run the virtual environment's Python without relying on activation.
- Explain why `.venv` should be recreated rather than moved.
- Document setup commands clearly for teammates.

## 🧠 Layman Explanation

Creating a virtual environment is like placing a labeled toolbox beside a project. You can open the toolbox when working on that project, close it when finished, and rebuild it from a list if it goes missing.

> Key mental model: activation changes which toolbox your terminal reaches for first.

## 🌍 Why This Matters

In real jobs, setup instructions must work on more than one machine. A teammate on Windows, a CI runner on Linux, and your own laptop may all run the same project. A clear `.venv` habit reduces setup confusion because the environment lives beside the project and has predictable commands.

| Task | Windows PowerShell | macOS/Linux Shell |
|---|---|---|
| Create environment | `py -3.14 -m venv .venv` | `python3.14 -m venv .venv` |
| Activate | `.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |
| Run Python directly | `.venv\Scripts\python -m pip --version` | `.venv/bin/python -m pip --version` |
| Leave environment | `deactivate` | `deactivate` |

## 📚 Concept Walkthrough

The standard library module `venv` creates a folder containing a Python executable, activation scripts, and a place where installed packages can live. The common folder name is `.venv`.

Activation is convenient, but it is not magic. It mainly adjusts your shell so `python` and installed command-line tools resolve to the environment first. You can also call the environment's Python executable directly, which is often clearer in scripts and documentation.

## 💻 Code Example

This helper prints the expected interpreter path for a project-local `.venv` without creating or modifying the environment.

```python
from __future__ import annotations

import os
from pathlib import Path


def expected_venv_python(project_root: Path) -> Path:
    if os.name == "nt":
        return project_root / ".venv" / "Scripts" / "python.exe"
    return project_root / ".venv" / "bin" / "python"


def setup_commands(project_root: Path) -> list[str]:
    python_path = expected_venv_python(project_root)
    return [
        "py -3.14 -m venv .venv",
        f"{python_path} -m pip --version",
        f"{python_path} -c \"import sys; print(sys.executable)\"",
    ]


def main() -> None:
    root = Path("sample_project").resolve()
    for command in setup_commands(root):
        print(command)


if __name__ == "__main__":
    main()
```

The script uses paths as documentation. It does not run shell commands for you, which keeps the example safe and reviewable.

## ⚠️ Common Mistakes

- Creating `.venv` in a random parent folder and forgetting which project uses it.
- Moving a `.venv` folder to another machine instead of recreating it.
- Assuming activation is required for every command.
- Running `pip install` without checking which Python it targets.
- Ignoring Windows execution-policy errors instead of documenting the fix.

## 💡 Reminder

Activation is a convenience for humans. For repeatable scripts, the environment's exact Python path is often clearer.

## 🧼 Clean-Code Lens

- Put `.venv` at the project root unless the team has another convention.
- Add `.venv/` to `.gitignore`.
- Document both Windows and POSIX commands when teaching or onboarding.
- Prefer `python -m pip` over plain `pip` so the command targets a known interpreter.
- Recreate environments from instructions instead of copying environment folders.

## 🧪 Practice Tasks

1. Create a folder named `packaging_month_01_lab`.
2. Create `.venv` inside it using Python 3.14.
3. Activate the environment and run `python --version`.
4. Run the environment's Python directly without activation.
5. Write a `SETUP.md` note with the commands you used.

## ✅ Knowledge Check

1. What does the `venv` module create?
2. What does activation change in your terminal?
3. Why can direct interpreter paths be useful?
4. Why should `.venv` be recreated instead of moved?
5. Where should `.venv/` usually appear in a project?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: environment folder, PATH priority, exact interpreter, non-movable disposable setup, .gitignore
  WATCH: activation is useful but not required for every command
END

PRACTICE
BEGIN
  CONSIDER: project root, Python 3.14, version output, direct path, setup note
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `venv`](https://docs.python.org/3.14/library/venv.html)
- [Python Packaging User Guide: Creating and using virtual environments](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/)
- [Official Python 3.14 setup and usage documentation](https://docs.python.org/3.14/using/index.html)
- [pip documentation: User Guide](https://pip.pypa.io/en/stable/user_guide/)

## 🧭 Takeaways

- `python -m venv .venv` creates a project-local environment.
- Activation changes terminal command resolution.
- Direct interpreter paths make setup checks explicit.
- Virtual environments are disposable and not meant to be copied.
- Good setup notes are part of professional packaging work.
