# Local Quality Gate Before CI

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why local checks should run before CI.
- Plan a small quality gate with ordered steps.
- Separate command planning from shell execution.
- Recognize when CI should mirror local commands.

## 🧠 Layman Explanation

CI is a shared safety net, not a place to discover every avoidable mistake. Running local checks first is like checking your work before handing it to a teammate.

A local quality gate is a small list of commands or checks that you run before pushing. It should be clear, repeatable, and close to what CI will run later.

> Key mental model: CI should confirm your local discipline, not replace it.

## 🌍 Why This Matters

Teams lose time when every tiny syntax error or missing test is discovered only after a remote workflow runs. A local gate catches fast mistakes, shortens feedback loops, and makes CI results easier to trust.

Security matters here because quality gates often involve command execution. Beginner code should plan commands as argument lists and avoid shell strings that mix trusted and untrusted input.

## 📚 Concept Walkthrough

| Gate Step | Local Purpose | CI Purpose |
|---|---|---|
| Compile check | Catch syntax errors quickly | Confirm files parse in a clean runner |
| Unit tests | Verify package behavior | Repeat the behavior check for the branch |
| Static checks | Catch known risky patterns | Enforce team consistency |
| Report summary | Explain what ran | Leave review evidence |

## 💻 Code Example

This example creates a safe command plan. It does not execute subprocesses.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GateStep:
    name: str
    command: tuple[str, ...]
    purpose: str
    required: bool = True


def build_quality_gate(package_name: str) -> list[GateStep]:
    cleaned = package_name.strip().replace("-", "_")
    if not cleaned.isidentifier():
        raise ValueError("package name must be a valid Python identifier")

    return [
        GateStep(
            name="compile package",
            command=("python", "-m", "compileall", f"src/{cleaned}"),
            purpose="catch syntax errors before tests import modules",
        ),
        GateStep(
            name="run tests",
            command=("python", "-m", "pytest", "tests"),
            purpose="verify user-visible behavior",
        ),
        GateStep(
            name="show package metadata",
            command=("python", "-m", "pip", "show", cleaned),
            purpose="inspect installed package metadata after editable install",
            required=False,
        ),
    ]


def format_gate(steps: list[GateStep]) -> str:
    lines = ["Local Quality Gate", "=================="]
    for step in steps:
        requirement = "required" if step.required else "optional"
        lines.append(f"- {step.name} ({requirement}): {' '.join(step.command)}")
        lines.append(f"  Purpose: {step.purpose}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(format_gate(build_quality_gate("support_tools")))
```

## ⚠️ Common Mistakes

- Running CI before trying the same command locally.
- Building command strings with user input and passing them through a shell.
- Letting local checks differ so much from CI that results cannot be compared.
- Making the gate too slow for routine work.
- Treating optional informational checks as required release blockers.

## 💡 Reminder

Good quality gates are small, boring, and easy to repeat.

## 🧼 Clean-Code Lens

- Store command arguments as tuples instead of shell strings.
- Validate package names before using them in paths.
- Keep required and optional checks explicit.
- Format the gate separately from gate construction.

## 🧪 Practice Tasks

1. Add a `ruff check .` planning step.
2. Add a `python -m pytest -q` variant for fast local runs.
3. Write a test that rejects a package name containing a slash.
4. Mark metadata inspection as optional and explain why.
5. Compare your local gate to a CI workflow draft.

## ✅ Knowledge Check

1. Why should local checks run before CI?
2. Why does the example keep commands as tuples?
3. Why is package-name validation important?
4. What makes a quality gate too heavy for daily use?
5. Why should CI and local checks be similar?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: fast feedback, respect shared runners, fewer avoidable failures
END

CHECK 2
BEGIN
  KEYWORDS: no shell string, safer subprocess arguments
END

CHECK 3
BEGIN
  KEYWORDS: path safety, command clarity, injection boundary
END

CHECK 4
BEGIN
  KEYWORDS: slow loop, skipped checks, developer friction
END

CHECK 5
BEGIN
  KEYWORDS: reproducible, comparable, trust CI
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: compileall](https://docs.python.org/3.14/library/compileall.html)
- [Official Python 3.14 documentation: subprocess](https://docs.python.org/3.14/library/subprocess.html)
- [Official Python 3.14 documentation: venv](https://docs.python.org/3.14/library/venv.html)
- [Official pytest documentation: how to invoke pytest](https://docs.pytest.org/en/stable/how-to/usage.html)

## 🧭 Takeaways

- CI should repeat important checks, not be the first test attempt.
- Safe command planning avoids shell-string surprises.
- A local gate should be quick enough to use often.
- Required and optional checks should be visibly different.

