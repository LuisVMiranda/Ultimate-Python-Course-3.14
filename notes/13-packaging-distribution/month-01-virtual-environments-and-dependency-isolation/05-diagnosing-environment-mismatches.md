# Diagnosing Environment Mismatches

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Recognize common symptoms of environment mismatch.
- Gather evidence before changing code or reinstalling packages.
- Compare interpreter, prefix, pip location, and current folder.
- Explain why "module not found" is often a setup problem.
- Write a short diagnostic note for teammates.

## 🧠 Layman Explanation

An environment mismatch happens when you put a tool in one toolbox but ask another toolbox to use it. The tool exists, but not where the current Python is looking.

> Key mental model: before reinstalling, prove which Python is actually running.

## 🌍 Why This Matters

Many beginner packaging problems are not code problems. A web app fails because the terminal uses the global Python. A test runner fails because the IDE selected a different interpreter. A package seems missing because it was installed into another environment. Professional debugging starts by collecting facts.

| Symptom | Likely Question | Evidence To Collect |
|---|---|---|
| `ModuleNotFoundError` | Which Python is running? | `sys.executable` |
| `pip install` worked but import fails | Did pip target this interpreter? | `python -m pip --version` |
| Different behavior in editor and terminal | Do they use the same interpreter? | Interpreter path in both places |
| Command works only after activation | Is PATH different? | Direct `.venv` Python path |

## 📚 Concept Walkthrough

A useful environment diagnostic should answer:

- What Python executable is running?
- Is it inside a virtual environment?
- Where is the current folder?
- Can Python find pip?
- What command should the learner run next?

This evidence keeps the fix small. Instead of reinstalling everything, you can select the right interpreter, activate the right environment, or recreate `.venv` from instructions.

## 💻 Code Example

Save this as `environment_doctor.py` inside a project folder.

```python
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def diagnose_environment() -> dict[str, str | bool]:
    in_venv = sys.prefix != sys.base_prefix
    pip_available = importlib.util.find_spec("pip") is not None
    return {
        "python_version": sys.version.split()[0],
        "python_executable": sys.executable,
        "in_virtual_environment": in_venv,
        "prefix": sys.prefix,
        "base_prefix": sys.base_prefix,
        "pip_importable": pip_available,
        "current_folder": str(Path.cwd()),
    }


def recommendation(report: dict[str, str | bool]) -> str:
    if not report["in_virtual_environment"]:
        return "Create or activate .venv, then rerun this diagnostic."
    if not report["pip_importable"]:
        return "Recreate .venv or bootstrap pip using documented setup steps."
    return "Environment evidence looks consistent; debug the project-specific error next."


def main() -> None:
    report = diagnose_environment()
    for key, value in report.items():
        print(f"{key}: {value}")
    print(f"next_step: {recommendation(report)}")


if __name__ == "__main__":
    main()
```

The diagnostic does not install packages. It reports facts so the next action is less random.

## ⚠️ Common Mistakes

- Reinstalling a package repeatedly without checking the interpreter path.
- Assuming the IDE and terminal use the same environment.
- Changing source code to work around a setup issue.
- Deleting the project folder when only `.venv` should be recreated.
- Sharing screenshots of errors without command output or environment evidence.

## 💡 Reminder

Environment bugs are solved with evidence: executable path, prefix, current folder, and targeted pip command.

## 🧼 Clean-Code Lens

- Keep diagnostics read-only where possible.
- Print exact paths, not vague labels.
- Recommend one next step, not five random guesses.
- Avoid exposing private user paths in public issue reports.
- Treat setup debugging as part of project maintenance.

## 🧪 Practice Tasks

1. Run the diagnostic outside a virtual environment and record the recommendation.
2. Run the diagnostic inside `.venv` and compare the output.
3. Write a short bug note with command, output, interpreter path, and next step.
4. Explain why `ModuleNotFoundError` does not always mean the package is unavailable everywhere.
5. Identify which details should be removed before sharing output publicly.

## ✅ Knowledge Check

1. What evidence should you collect before reinstalling a package?
2. Why can an IDE and terminal disagree about installed packages?
3. What does `pip_importable` prove and not prove?
4. Why should diagnostics avoid changing the environment automatically?
5. What private information can appear in environment reports?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: executable path, selected interpreter, pip module presence only, read-only safety, local user paths
  WATCH: diagnostics guide action but do not replace dependency review
END

PRACTICE
BEGIN
  CONSIDER: outside report, inside report, bug note, wrong toolbox analogy, redact paths
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `sys`](https://docs.python.org/3.14/library/sys.html)
- [Official Python 3.14 documentation: `venv`](https://docs.python.org/3.14/library/venv.html)
- [Python Packaging User Guide: Installing Packages](https://packaging.python.org/en/latest/tutorials/installing-packages/)
- [pip documentation: User Guide](https://pip.pypa.io/en/stable/user_guide/)

## 🧭 Takeaways

- Many package errors are environment-selection errors.
- `sys.executable` is often the most important clue.
- `python -m pip` connects installation to a specific Python.
- Diagnostics should be factual and low-risk.
- Public reports should avoid exposing private paths.
