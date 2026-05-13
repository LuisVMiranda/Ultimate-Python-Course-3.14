# 04 - Dependencies, Virtual Environments, and Supply-Chain Hygiene

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why projects use virtual environments.
- Decide when a dependency belongs in project metadata.
- Read basic dependency specifiers.
- Describe supply-chain risks in beginner-friendly language.
- Keep a small package lightweight and easier to audit.

## 🧠 Layman Explanation

A virtual environment is a separate toolbox for one project. Instead of throwing every tool for every job into one giant garage, each project gets the tools it needs.

A dependency is a tool your project asks someone else to provide. Dependencies are useful, but every extra one adds trust, maintenance, compatibility, and security questions.

> Mental model: every dependency is borrowed code, so borrow only what the project truly needs.

## 🌍 Why This Matters

Professional Python teams care about dependencies because they affect:

- Installation speed.
- Security reviews.
- License obligations.
- Production reliability.
- Upgrade effort.
- Debugging complexity.
- Long-term maintenance.

For a beginner command-line utility, the best dependency is often no dependency at all. The standard library can handle many early projects.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Virtual environment | Project-specific Python environment | Isolate installed packages |
| Runtime dependency | Package needed by users | Listed in `[project].dependencies` |
| Development dependency | Tool needed by contributors | Tests, formatters, linters |
| Version specifier | Rule for acceptable versions | `requests >= 2.32, < 3` |
| Extra | Optional dependency group for features | `tool[rich-output]` |
| Supply chain | People, tools, and packages your project depends on | Package indexes, maintainers, build tools |

Python's `venv` module creates lightweight virtual environments. Packaging tools and `pip` then install packages into that environment instead of the base Python installation.

## 💻 Code Example

Create and use a virtual environment before installing or testing a package:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

On macOS or Linux, activation usually looks like this:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

The `-e` install is an editable install. It lets the environment point at your working source while you are developing.

## 📦 Runtime vs Development Dependencies

For the `taskcheck` capstone, the first version can use only the standard library:

```toml
[project]
name = "taskcheck"
version = "0.1.0"
requires-python = ">=3.14"
dependencies = []
```

If a future version used a third-party output library, it might become an optional feature instead of a mandatory dependency:

```toml
[project.optional-dependencies]
pretty = ["rich >= 13.9, < 14"]
```

That keeps the core tool small while allowing users to opt into richer output.

## 🧪 Realistic Example: Dependency Review Notes

Before adding a dependency, write down why it is needed:

```python
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DependencyDecision:
    name: str
    reason: str
    runtime_required: bool
    standard_library_alternative: str | None


def should_add_runtime_dependency(decision: DependencyDecision) -> bool:
    if not decision.runtime_required:
        return False
    if decision.standard_library_alternative:
        return False
    return bool(decision.reason.strip())
```

This is a teaching model, not a packaging tool. It trains the habit of asking whether a dependency is necessary.

## 🔐 Supply-Chain Hygiene

Supply-chain hygiene means reducing the chance that borrowed code, package names, credentials, or build steps hurt users.

| Risk | Beginner-Friendly Meaning | Safer Habit |
|---|---|---|
| Typo-squatting | A malicious package uses a name close to a real one | Check names carefully before installing |
| Overbroad ranges | A future major version breaks your project | Use thoughtful version bounds |
| Dependency bloat | Too many packages for a small job | Prefer the standard library when enough |
| Secret leakage | Tokens appear in files or upload commands | Use environment variables and secret managers |
| Untrusted scripts | Install/build steps run code | Install from known sources and review changes |
| Abandoned packages | Maintainers no longer fix issues | Check project activity before depending on it |

Do not copy install commands from random websites into production work. Prefer official documentation and known package indexes.

## ⚠️ Common Mistakes

- Installing packages globally instead of inside a virtual environment.
- Adding dependencies for tasks the standard library already handles.
- Pinning nothing and accepting any future version.
- Pinning everything forever without an upgrade plan.
- Putting test-only tools in runtime dependencies.
- Committing `.venv/` or downloaded packages.
- Pasting package index tokens into commands that are saved in shell history.

## 💡 Reminder

A lightweight package is easier to install, audit, test, and trust.

## 🧼 Clean-Code Lens

- Start with standard-library solutions when they are clear and maintainable.
- Add dependencies for real value, not novelty.
- Keep runtime dependencies minimal.
- Use optional dependencies for optional features.
- Document why each dependency exists.
- Recreate environments instead of moving or copying them.
- Keep secrets out of `pyproject.toml`, README examples, and command history.

## 🧪 Practice Tasks

1. Create a virtual environment for a local package project.
2. Install the package in editable mode.
3. Classify three packages as runtime, development, or unnecessary for `taskcheck`.
4. Write one optional dependency group for a hypothetical pretty-output feature.
5. List three checks you would perform before adding a new third-party package.

## ✅ Knowledge Check

1. Why should projects use virtual environments?
2. What is the difference between runtime and development dependencies?
3. Why is "no dependency" sometimes the best dependency?
4. What is typo-squatting?
5. Why should secrets never appear in packaging files?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: python -m venv, activation, isolated site-packages
END

TASK 2
BEGIN
  CONSIDER: python -m pip install -e ., current environment, import package
END

TASK 3
BEGIN
  CONSIDER: needed by users, needed by tests, standard library replacement
END

TASK 4
BEGIN
  CONSIDER: project.optional-dependencies, feature name, version bounds
END

TASK 5
BEGIN
  CONSIDER: official docs, maintainer activity, license, package name, version range
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: isolation, user install needs, auditability, malicious similar name, credential leakage
END
```

## 🔗 Resources

- [Python 3.14 `venv` documentation](https://docs.python.org/3.14/library/venv.html)
- [Python Packaging User Guide: Install packages in a virtual environment using pip and venv](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/)
- [Python Packaging User Guide: Dependency specifiers](https://packaging.python.org/en/latest/specifications/dependency-specifiers/)
- [Python Packaging User Guide: install_requires vs requirements files](https://packaging.python.org/en/latest/discussions/install-requires-vs-requirements/)

## 🧭 Takeaways

- Virtual environments isolate one project's installed packages.
- Runtime dependencies are part of the user install contract.
- Development tools should not automatically become user dependencies.
- Every dependency adds maintenance and trust cost.
- Small, standard-library-first tools are often stronger beginner portfolio projects.

