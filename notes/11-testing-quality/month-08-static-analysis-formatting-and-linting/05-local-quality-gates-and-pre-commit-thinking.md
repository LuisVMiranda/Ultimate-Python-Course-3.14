# Local Quality Gates And Pre-Commit Thinking

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a local quality gate in practical terms.
- Combine syntax, formatting, linting, and tests into one repeatable check.
- Use `subprocess.run()` safely with argument lists.
- Design reports that help developers fix the next problem.

## 🧠 Layman Explanation

A quality gate is a checkpoint. Before code moves forward, it must pass a small set of agreed checks.

Local quality gates run on your machine before a pull request or CI run. They save time because obvious problems are fixed before other people or automation spend effort on them.

> Key mental model: a local gate is a rehearsal for review and CI.

## 🌍 Why This Matters

Teams often use tools such as Ruff, pytest, coverage, and pre-commit hooks. The exact stack varies, but the habit is stable: run the same checks the same way, keep output readable, and avoid hidden machine dependencies.

This lesson uses safe subprocess patterns. It passes command arguments as a list, avoids `shell=True`, sets the working directory explicitly, and captures output for a short report.

## 📚 Concept Walkthrough

| Gate Step | Purpose | Failure Should Tell You |
|---|---|---|
| Syntax check | Python can parse files | Which file blocks basic reading |
| Format check | Style is consistent | Which files need formatting |
| Lint check | Common risks are visible | Which rule needs attention |
| Tests | Behavior is protected | Which behavior changed |
| Summary | Developer knows next action | What to fix first |

Start gates small. A noisy gate trains developers to ignore it.

## 💻 Code Example

Save this as `local_quality_gate.py` and run it with `python local_quality_gate.py`.

```python
from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory


@dataclass(frozen=True)
class GateStep:
    name: str
    command: list[str]


@dataclass(frozen=True)
class GateResult:
    name: str
    returncode: int
    output: str


def run_gate_step(step: GateStep, cwd: Path) -> GateResult:
    completed = subprocess.run(
        step.command,
        cwd=cwd,
        text=True,
        capture_output=True,
        check=False,
    )
    combined_output = "\n".join(
        part.strip() for part in [completed.stdout, completed.stderr] if part.strip()
    )
    return GateResult(
        name=step.name,
        returncode=completed.returncode,
        output=combined_output or "no output",
    )


def summarize(results: list[GateResult]) -> list[str]:
    lines: list[str] = []
    for result in results:
        status = "PASS" if result.returncode == 0 else "FAIL"
        first_line = result.output.splitlines()[0]
        lines.append(f"{status}: {result.name}: {first_line}")
    return lines


def main() -> None:
    with TemporaryDirectory() as temp_dir:
        project = Path(temp_dir)
        (project / "support_tool.py").write_text(
            "def normalize(value):\n    return value.strip().lower()\n",
            encoding="utf-8",
        )
        steps = [
            GateStep(
                name="compile",
                command=[sys.executable, "-m", "py_compile", "support_tool.py"],
            )
        ]
        results = [run_gate_step(step, project) for step in steps]

    for line in summarize(results):
        print(line)


if __name__ == "__main__":
    main()
```

This example runs only a compile step so it works anywhere Python is available. A real project can add commands such as `ruff format --check`, `ruff check`, and `pytest` after the team installs and documents those tools.

## ⚠️ Common Mistakes

- Using `shell=True` when a list of arguments is enough.
- Running quality commands from an unpredictable working directory.
- Printing huge logs instead of a useful summary.
- Making local gates stricter than CI without explaining why.
- Adding tools before the team agrees on how to handle failures.

## 💡 Reminder

A quality gate should be boring to run and clear when it fails.

## 🧼 Clean-Code Lens

- Store each gate step as data.
- Keep command execution in one function.
- Capture output and summarize the first useful line.
- Avoid live network calls in local quality checks.
- Document how developers can run the same gate.

## 🧪 Practice Tasks

1. Add a second compile step for another generated file.
2. Change the sample file to invalid syntax and inspect the summary.
3. Add a `GateStep` placeholder for `ruff check` without running it.
4. Explain why `cwd` should be explicit.
5. Write a short gate policy for a beginner project.

## ✅ Knowledge Check

1. What is a local quality gate?
2. Why should subprocess commands use argument lists?
3. Why does the example set `cwd`?
4. Why should a gate summary be short?
5. Where do tests fit in a quality gate?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: repeatable checks, before review, before CI
END

CHECK 2
BEGIN
  KEYWORDS: no shell parsing, safer arguments, predictable command
END

CHECK 3
BEGIN
  KEYWORDS: project root, stable paths, less machine dependency
END

CHECK 4
BEGIN
  KEYWORDS: quick fix direction, readable output, no log flood
END

CHECK 5
BEGIN
  KEYWORDS: behavior verification, after basic static checks
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: subprocess](https://docs.python.org/3.14/library/subprocess.html)
- [Official Python 3.14 documentation: py_compile command-line usage](https://docs.python.org/3.14/library/py_compile.html#command-line-interface)
- [Ruff official documentation: configuring Ruff](https://docs.astral.sh/ruff/configuration/)

## 🧭 Takeaways

- Local gates help developers catch obvious issues before review.
- Safe subprocess calls use argument lists and explicit working directories.
- Quality gates should report actionable failures.
- A small reliable gate is better than a large noisy one.
