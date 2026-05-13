# Installing Packages With `python -m pip`

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why `python -m pip` is safer than plain `pip`.
- Install dependencies into the intended virtual environment.
- Distinguish standard-library modules from third-party packages.
- Avoid installing packages from unreviewed or secret-bearing sources.
- Record installation evidence for troubleshooting.

## 🧠 Layman Explanation

If `python` is the toolbox, `pip` is the tool that adds more tools to it. Running plain `pip` can be like shouting "put this tool somewhere" and hoping the right toolbox hears you. Running `python -m pip` points to the toolbox first, then asks its installer to work.

> Key mental model: choose the Python first, then install through that Python.

## 🌍 Why This Matters

Package installation is a supply-chain boundary. A package can execute code during build or install, bring dependencies, and change what your project imports. Professionals install deliberately, from trusted sources, into isolated environments, and with enough notes to reproduce the setup.

| Command Habit | Risk | Better Habit |
|---|---|---|
| `pip install package` | May target unexpected Python | `python -m pip install package` |
| Installing globally | Can break other projects | Install inside `.venv` |
| Copying commands from random pages | May include unsafe flags | Check official docs first |
| Installing from private URLs in examples | Leaks source or credentials | Use documented public package names or local fixtures |

## 📚 Concept Walkthrough

Python includes many modules in the standard library, such as `json`, `pathlib`, `sqlite3`, and `unittest`. You import those without installing anything from PyPI.

Third-party packages are installed into an environment. In beginner work, install only what the project needs. Every dependency adds maintenance, security, compatibility, and review cost.

Useful checks:

```powershell
python -m pip --version
python -m pip list
python -m pip install "SomeProject>=1,<2"
```

The examples use placeholder package names. In real work, choose actual packages only after reading official project documentation.

## 💻 Code Example

This script checks whether a module is available without trying to install anything.

```python
from __future__ import annotations

import importlib.util


def module_available(module_name: str) -> bool:
    if not module_name or not module_name.replace("_", "").isalnum():
        raise ValueError("module_name must be a simple import name")
    return importlib.util.find_spec(module_name) is not None


def availability_report(module_names: list[str]) -> dict[str, bool]:
    return {name: module_available(name) for name in module_names}


def main() -> None:
    modules = ["json", "pathlib", "unittest", "definitely_missing_training_module"]
    for name, available in availability_report(modules).items():
        print(f"{name}: {'available' if available else 'not installed'}")


if __name__ == "__main__":
    main()
```

This is a safe diagnostic because it does not contact the internet, install packages, or execute package code beyond normal import discovery.

## ⚠️ Common Mistakes

- Installing a package before checking whether the standard library already solves the problem.
- Using plain `pip` while another Python version is active.
- Installing packages from URLs that contain credentials.
- Treating `pip list` output as a carefully designed dependency file.
- Forgetting to write down why a dependency was added.

## 💡 Reminder

Every dependency should earn its place. If the standard library is enough, use it.

## 🧼 Clean-Code Lens

- Use small, focused dependencies.
- Prefer official docs and maintained packages.
- Install inside `.venv`, not globally.
- Keep installation commands in setup documentation.
- Avoid storing tokens, private indexes, or local user paths in shared files.

## 🧪 Practice Tasks

1. Run `python -m pip --version` inside a virtual environment.
2. Check whether `json`, `pathlib`, and `unittest` are available without installing anything.
3. Write a short decision note explaining when a third-party package is justified.
4. Draft a safe install command using a placeholder package name and a version range.
5. Explain why a command containing a private token should not be committed.

## ✅ Knowledge Check

1. Why is `python -m pip` preferred over plain `pip`?
2. What is the difference between a standard-library module and a third-party package?
3. Why should dependencies be installed inside `.venv`?
4. What security risk can appear in package install URLs?
5. Why is dependency justification useful in a team?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: target interpreter, bundled module, isolated install, token leakage, reviewable dependency decision
  WATCH: do not recommend global installs for project dependencies
END

PRACTICE
BEGIN
  CONSIDER: pip version evidence, import discovery, justification note, version range, no secrets
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `venv`](https://docs.python.org/3.14/library/venv.html)
- [Python Packaging User Guide: Installing Packages](https://packaging.python.org/en/latest/tutorials/installing-packages/)
- [Python Packaging User Guide: Install packages in a virtual environment](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/)
- [pip documentation: Requirements File Format](https://pip.pypa.io/en/stable/reference/requirements-file-format/)

## 🧭 Takeaways

- Pick the interpreter before installing packages.
- `python -m pip` reduces environment confusion.
- Standard-library modules do not need PyPI installs.
- Install commands can expose security and privacy risks.
- Dependency decisions should be documented.
