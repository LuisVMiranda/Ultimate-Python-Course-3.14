# Why Project Isolation Matters

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain virtual-environment isolation in everyday language.
- Describe why global package installs become risky as projects grow.
- Identify the difference between a Python installation, a project folder, and a virtual environment.
- Inspect whether the current interpreter is running inside a virtual environment.
- Apply safe habits before installing third-party packages.

## 🧠 Layman Explanation

Imagine every project is a kitchen. One kitchen needs flour, another needs rice, and another needs allergy-safe ingredients. If every kitchen shares one unlabeled pantry, people eventually grab the wrong thing.

A virtual environment is a small project pantry. It lets one Python project keep its own installed packages without mixing them with another project.

> Key mental model: a virtual environment keeps a project's tools close to the project and away from unrelated projects.

## 🌍 Why This Matters

Professional Python work almost always depends on libraries. Web apps use framework packages, data projects use analysis packages, automation tools use API clients, and testing projects use test libraries. If every project installs dependencies into the same global Python, one upgrade can break work that used to run.

| Situation | Without Isolation | With Isolation |
|---|---|---|
| Two projects need different library versions | One project may break | Each project keeps its version |
| A teammate recreates your project | Setup is guesswork | Setup steps are documented |
| You test a new package | It pollutes the global install | It stays inside one environment |
| You delete an experiment | Leftover packages remain | Delete the environment folder |

## 📚 Concept Walkthrough

There are three folders or tools beginners often mix together:

| Piece | Plain Meaning | Professional Meaning |
|---|---|---|
| Python installation | The main Python tool on the computer | The base interpreter and standard library |
| Project folder | Your source files and docs | The version-controlled work directory |
| Virtual environment | A project-specific package area | An isolated interpreter context with its own `site-packages` |

A virtual environment should be treated as disposable. You do not place source code inside it, and you normally do not commit it to Git. Instead, you commit the instructions needed to recreate it.

## 💻 Code Example

Run this script with your normal Python and then again from inside a virtual environment later in the month.

```python
from __future__ import annotations

import sys
from pathlib import Path


def environment_report() -> dict[str, str | bool]:
    return {
        "python_executable": sys.executable,
        "prefix": sys.prefix,
        "base_prefix": sys.base_prefix,
        "in_virtual_environment": sys.prefix != sys.base_prefix,
        "current_folder": str(Path.cwd()),
    }


def main() -> None:
    for name, value in environment_report().items():
        print(f"{name}: {value}")


if __name__ == "__main__":
    main()
```

The important line is `sys.prefix != sys.base_prefix`. When it is true, the current Python process is running from a virtual environment.

## ⚠️ Common Mistakes

- Installing packages globally because it seems faster in the moment.
- Saving project code inside `.venv`.
- Committing `.venv` to source control.
- Assuming `python` always points to the same interpreter.
- Deleting a requirements file and keeping only the already-installed environment.

## 💡 Reminder

The environment is not the project. The environment is a recreated workspace around the project.

## 🧼 Clean-Code Lens

- Keep project files outside `.venv`.
- Name the virtual environment predictably, usually `.venv`.
- Use setup notes so another person can recreate your environment.
- Prefer small dependency sets until a project truly needs more.
- Treat dependency changes as code changes that deserve review.

## 🧪 Practice Tasks

1. Write a short note explaining why two projects may need separate environments.
2. Run the code example and record whether `in_virtual_environment` is true or false.
3. List three files that belong in the project folder and three files that belong inside `.venv`.
4. Add `.venv/` to a sample `.gitignore` file.
5. Explain why deleting `.venv` should not delete your source code.

## ✅ Knowledge Check

1. What problem does a virtual environment solve?
2. Why should `.venv` usually not be committed to source control?
3. What does `sys.prefix != sys.base_prefix` tell you?
4. Why is a project folder different from a virtual environment?
5. What should be committed so another developer can recreate the environment?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: isolated packages, disposable environment, prefix comparison, source folder separation, recreate instructions
  WATCH: do not describe .venv as the place where source code lives
END

PRACTICE
BEGIN
  CONSIDER: separate versions, report output, project files, .gitignore, safe deletion
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `venv`](https://docs.python.org/3.14/library/venv.html)
- [Python Packaging User Guide: Install packages in a virtual environment](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/)
- [Official Python 3.14 documentation: `sys`](https://docs.python.org/3.14/library/sys.html)
- [pip documentation](https://pip.pypa.io/en/stable/)

## 🧭 Takeaways

- Isolation prevents one project from accidentally breaking another.
- A virtual environment is disposable and recreated from instructions.
- Project code belongs outside `.venv`.
- `sys.prefix` and `sys.base_prefix` help diagnose environment state.
- Dependency changes should be intentional and reviewable.
