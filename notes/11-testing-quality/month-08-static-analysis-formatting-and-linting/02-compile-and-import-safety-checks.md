# Compile And Import Safety Checks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why syntax checks should happen before runtime checks.
- Use `py_compile` to verify a Python file without importing it.
- Separate safe compilation from risky import side effects.
- Report syntax failures in a clean, privacy-aware way.

## 🧠 Layman Explanation

Before testing whether a machine works, you first check whether its pieces are assembled in a valid shape. Python has the same idea. A file must be valid Python before tests, linters, or users can do much with it.

Compiling a file checks whether Python can parse it into bytecode. Importing a file can run top-level code. That difference matters.

> Key mental model: compile checks shape; import may run behavior.

## 🌍 Why This Matters

In real teams, quality gates often start with a fast syntax check. A single missing colon can break test collection, CI, packaging, or deployment. Catching that first keeps later errors easier to understand.

This lesson uses local temporary project files and does not import them. That is intentional. A project file might create folders, read environment variables, open network connections, or print private data at import time.

## 📚 Concept Walkthrough

| Operation | Runs Top-Level Code? | Good For | Risk |
|---|---:|---|---|
| `ast.parse(source)` | No | Inspecting source strings | Does not create bytecode |
| `py_compile.compile(path)` | No normal import | Checking file syntax | Writes cache unless directed |
| `compileall` | No normal import | Checking many files | May create `__pycache__` |
| `import module` | Yes | Using module behavior | Top-level side effects |
| Running tests | Yes | Behavior verification | Requires controlled fixtures |

Use the lightest check that answers the current question.

## 💻 Code Example

Save this as `compile_safety_check.py` and run it with `python compile_safety_check.py`.

```python
from __future__ import annotations

import py_compile
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory


@dataclass(frozen=True)
class CompileResult:
    path: Path
    ok: bool
    message: str


def compile_python_file(path: Path) -> CompileResult:
    try:
        py_compile.compile(path, cfile=None, doraise=True, quiet=2)
    except py_compile.PyCompileError as error:
        return CompileResult(path=path, ok=False, message=error.exc_type_name)
    return CompileResult(path=path, ok=True, message="compiled")


def summarize_results(results: list[CompileResult]) -> list[str]:
    lines: list[str] = []
    for result in results:
        status = "PASS" if result.ok else "FAIL"
        lines.append(f"{status}: {result.path.name}: {result.message}")
    return lines


def main() -> None:
    with TemporaryDirectory() as temp_dir:
        project = Path(temp_dir)
        good_file = project / "good_module.py"
        bad_file = project / "bad_module.py"

        good_file.write_text("def normalize(value):\n    return value.strip().lower()\n", encoding="utf-8")
        bad_file.write_text("def broken(value)\n    return value\n", encoding="utf-8")

        results = [compile_python_file(good_file), compile_python_file(bad_file)]

    for line in summarize_results(results):
        print(line)


if __name__ == "__main__":
    main()
```

The report names only local file names and exception types. It avoids dumping entire source files or machine-specific folder paths.

## ⚠️ Common Mistakes

- Importing files just to check syntax.
- Letting compile reports leak full private workstation paths unnecessarily.
- Treating syntax success as proof that business rules are correct.
- Running compile checks after slower checks instead of before them.
- Forgetting that generated `__pycache__` folders may appear during compile checks.

## 💡 Reminder

When the question is "can Python read this file?", compile the file. Do not import it just to find out.

## 🧼 Clean-Code Lens

- Keep syntax-check results structured.
- Report enough detail to fix the problem, but avoid private path noise.
- Handle `PyCompileError` directly.
- Use temporary or workspace-local folders for demonstrations.
- Put behavior tests after syntax checks in a gate.

## 🧪 Practice Tasks

1. Add a third file with valid syntax but a wrong calculation.
2. Explain why that third file passes compilation.
3. Change the report to include `path.relative_to(project)` in the demo.
4. Add a count of passed and failed files.
5. Write one rule for when a team should import a module during tests.

## ✅ Knowledge Check

1. What does `py_compile` check?
2. Why can importing be riskier than compiling?
3. What exception does the example catch for compile failures?
4. Why does the example avoid printing full temporary paths?
5. What kind of bug can compilation never prove correct?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: syntax, bytecode, parseable file
END

CHECK 2
BEGIN
  KEYWORDS: top-level code, side effects, environment
END

CHECK 3
BEGIN
  KEYWORDS: py_compile.PyCompileError
END

CHECK 4
BEGIN
  KEYWORDS: privacy, stable output, less noise
END

CHECK 5
BEGIN
  KEYWORDS: business behavior, logic, runtime data
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: py_compile](https://docs.python.org/3.14/library/py_compile.html)
- [Official Python 3.14 documentation: compileall](https://docs.python.org/3.14/library/compileall.html)
- [Official Python 3.14 documentation: import system](https://docs.python.org/3.14/reference/import.html)

## 🧭 Takeaways

- Syntax checks are a fast first gate.
- Compiling is different from importing.
- Quality reports should be useful without leaking unnecessary local details.
- Compile checks belong beside tests, not in place of them.
