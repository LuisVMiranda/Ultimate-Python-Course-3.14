# 02 - Modules, Imports, and Entry Points

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a Python module is.
- Split a small program into importable files.
- Use `import` and `from ... import ...` clearly.
- Explain why `if __name__ == "__main__"` matters.
- Explain when a package should use `__main__.py`.
- Run project code as a script and as a module.

## 🧠 Layman Explanation

A module is a labeled page in your project notebook. Instead of writing every idea on one long page, you put related ideas on separate pages and refer to them when needed.

Python modules work the same way. A `.py` file can hold functions, constants, and other definitions. Another file can import those definitions instead of copying them.

> Mental model: importing is borrowing a named tool from another file, not copy-pasting the file by hand.

## 🌍 Why This Matters

Professional programs grow beyond one file. Teams split code so each file has a clear responsibility. This makes code easier to review, test, reuse, and replace.

The file organizer capstone will use one module for planning and one module for command-line behavior. That separation prevents a common beginner problem: a script that asks for input, moves files, prints output, and calculates logic all in one tangled place.

In a job setting, imports are also a reliability boundary. A teammate should be able to import your planning function in a test, a report script, or a future GUI without accidentally moving files, reading the terminal, or printing noisy output. Good module design makes code reusable because importing it is predictable.

## 🔎 Import Resolution as a Search Problem

When Python sees `import organizer.planner`, it does not magically know where your file is. It follows a search process:

| Step | What Python Tries | Beginner-Friendly Meaning |
|---|---|---|
| Built-in and already-loaded modules | Names Python already knows or cached imports | "Have I already loaded this tool?" |
| Current script or current working context | The folder at the front of the import path | "Is it near the program I am running?" |
| Environment paths and installed packages | Standard library, virtual environment, `site-packages` | "Is it installed as a known tool?" |
| Package path | Submodules inside a package folder | "Is this a page inside this labeled project section?" |

This search process explains several confusing bugs:

- A local file named `json.py` can shadow the real standard-library `json` module.
- Running from the wrong folder can make your project package disappear.
- Importing a package may run its `__init__.py`, so package startup code must stay boring.
- Editing a module in a long-running Python session may not reload it automatically.

> Professional mental model: import problems are usually location problems, name problems, or side-effect problems.

## 📚 Core Vocabulary

| Term | Meaning | Example |
|---|---|---|
| Module | A Python file that can be imported | `planner.py` |
| Package | A folder of modules | `organizer/` |
| Import | Load a module or name for use | `from organizer.planner import category_for` |
| Namespace | Where names live | `planner.category_for` |
| Entry point | Code path that starts the program | `main()` under `if __name__ == "__main__"` |
| Import path | Places Python searches for modules | Project root, standard library, installed packages |
| Side effect | Work that happens just by importing | Printing, reading input, moving files, opening network connections |
| Public API | Names another module is expected to use | `category_for(path)` |
| Private helper | Internal detail that may change | `_normalize_suffix(path)` |

## 💻 A First Import

Create `organizer/planner.py`:

```python
from pathlib import Path


CATEGORY_BY_EXTENSION = {
    ".pdf": "documents",
    ".docx": "documents",
    ".jpg": "images",
    ".jpeg": "images",
    ".png": "images",
    ".csv": "data",
    ".txt": "text",
}


def category_for(path: Path) -> str:
    return CATEGORY_BY_EXTENSION.get(path.suffix.lower(), "other")
```

Create `organizer/cli.py`:

```python
from pathlib import Path

from organizer.planner import category_for


def main() -> None:
    sample = Path("invoice.pdf")
    category = category_for(sample)
    print(f"{sample.name} belongs in {category}")


if __name__ == "__main__":
    main()
```

Run it from the project folder:

```powershell
python -m organizer.cli
```

The `-m` form asks Python to run the module by its package name.

## 🧱 A Package Shape That Scales

Once a project has more than one file, it helps to make the package shape explicit:

```text
file-organizer/
|-- README.md
|-- organizer/
|   |-- __init__.py
|   |-- __main__.py
|   |-- cli.py
|   |-- planner.py
|   `-- reports.py
`-- tests/
    `-- test_planner.py
```

| File | Purpose | Should Stay Calm On Import? |
|---|---|---:|
| `__init__.py` | Marks the folder as a package and can expose deliberate public names | Yes |
| `planner.py` | Reusable logic | Yes |
| `reports.py` | Formatting helpers | Yes |
| `cli.py` | Argument parsing and orchestration | Yes, until `main()` is called |
| `__main__.py` | Minimal package entry point for `python -m organizer` | Yes, except for the final function call |

Python's tutorial still treats `__init__.py` as the normal signal that a directory should be treated as a package. More advanced namespace-package patterns exist, but Month 02 is about clear, explicit project folders that teammates and tests can understand quickly.

If you want the whole package to run with `python -m organizer`, keep `__main__.py` tiny:

```python
from .cli import main


raise SystemExit(main())
```

This uses a relative import because `__main__.py` lives inside the package. The important design idea is not the dot itself. The important design idea is that `__main__.py` should delegate to reusable logic instead of becoming a second giant CLI file.

## 🧱 Separating Public API from Startup Code

A useful module often contains two kinds of code:

| Code Type | Belongs Where | Should Run on Import? | Example |
|---|---|---:|---|
| Pure decision logic | `planner.py` | No surprise work | `category_for(path)` |
| Formatting helpers | `reports.py` | No surprise work | `format_plan(plan)` |
| CLI parsing | `cli.py` | Only when `main()` is called | `parse_args(argv)` |
| File-changing behavior | A function called by `main()` after validation | Never automatically | `apply_plan(plan)` |

That boundary is what makes the project testable. Tests can import `category_for()` and `format_plan()` safely. The CLI can call those functions later after parsing arguments and confirming dry-run versus apply mode.

Here is a small standalone example of import-safe design:

```python
from pathlib import Path


def category_for(path: Path) -> str:
    categories = {
        ".csv": "data",
        ".jpg": "images",
        ".pdf": "documents",
        ".txt": "text",
    }
    return categories.get(path.suffix.lower(), "other")


def describe_file(path: Path) -> str:
    category = category_for(path)
    return f"{path.name}: {category}"


def main() -> None:
    sample = Path("report.csv")
    print(describe_file(sample))


if __name__ == "__main__":
    main()
```

If another module imports `category_for()` from this file, the functions become available, but `main()` does not run. That is the calm-import rule in practice.

## 🧭 Import Styles

| Style | Example | Good Use |
|---|---|---|
| Import whole module | `import pathlib` | When the module name gives useful context |
| Import a specific name | `from pathlib import Path` | When the name is common and clear |
| Import with alias | `import json as json_library` | Rare; useful only when it improves clarity |
| Import everything | `from planner import *` | Avoid in project code |

Avoid wildcard imports in real projects. They hide where names came from and can accidentally replace names that already exist.

## 🧪 Why `__name__` Matters

When Python runs a file directly, that file's `__name__` is `"__main__"`. When Python imports the file, the file's `__name__` is its module name.

That is why this pattern is useful:

```python
def main() -> None:
    print("Run the command-line behavior here.")


if __name__ == "__main__":
    main()
```

It means:

- Running the file starts the program.
- Importing the file does not accidentally start the program.
- Tests can import functions without triggering command-line behavior.

There are two common ways to start beginner project code:

| Command | What It Means | Professional Use |
|---|---|---|
| `python organizer/cli.py` | Run a file by its path | Fine for tiny scripts, but package imports can become awkward |
| `python -m organizer.cli` | Run a module by its package name | Better for package-shaped projects because imports match the project layout |

The `-m` habit matters because it keeps the package name visible. If `cli.py` imports `organizer.planner`, running with `python -m organizer.cli` from the project root usually matches how tests and future packaging tools will see the code.

When the package grows, `python -m organizer` is often even nicer than `python -m organizer.cli`. In that shape, Python looks for `organizer/__main__.py` and runs it as the package entry point. That is why a tiny `__main__.py` is a good long-term habit for tools that may later become installable command-line utilities.

## 🧠 Import Caching and Module State

Python does not rebuild a module from scratch every time you import it in the same interpreter session. After the first successful import, the module object is cached and reused. That behavior makes imports faster, but it also explains two beginner surprises:

1. Top-level setup code runs on the first import, not on every later import.
2. Editing a module file while a REPL or notebook is still open does not automatically refresh the imported module object.

```python
import importlib
import organizer.planner as planner

print(planner.category_for.__name__)

# After editing organizer/planner.py in a REPL session:
planner = importlib.reload(planner)
print(planner.category_for.__name__)
```

Use reloads carefully. For this month, the key lesson is simpler: avoid important mutable state at module top level unless you can explain who owns it. Constants such as `CATEGORY_BY_EXTENSION` are fine. Counters, open file handles, live network clients, and user-specific folders created at import time are not calm defaults.

> Professional mental model: import time should mostly define names, not start a workflow.

## 🧪 Entry-Point Testing Without Running the Real Terminal

Beginner CLIs often become hard to test because they read directly from the real terminal and print from every helper. A cleaner pattern is:

1. Keep parsing in a function that accepts `argv`.
2. Keep planning in functions that accept normal values.
3. Keep printing and file changes at the outer edge.
4. Make `main()` return an exit code when the command can succeed or fail.

```python
from pathlib import Path


def build_plan(source: Path, apply_changes: bool) -> list[str]:
    mode = "APPLY" if apply_changes else "PREVIEW"
    return [f"{mode}: scan {source}"]


def run(argv: list[str]) -> int:
    if not argv:
        print("Usage: organize SOURCE [--apply]")
        return 2

    source = Path(argv[0])
    apply_changes = "--apply" in argv[1:]

    for line in build_plan(source, apply_changes):
        print(line)

    return 0


def main() -> int:
    import sys

    return run(sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(main())
```

This example is still small, but it teaches a professional shape. `run(["sample_files"])` can be tested without depending on the user's real terminal. `build_plan()` can be tested without printing. `main()` is only the thin bridge to `sys.argv`.

The `raise SystemExit(main())` pattern is worth keeping because it lines up with how packaged console scripts behave later. One important detail from the standard-library `__main__` guidance: `sys.exit()` treats strings as failure messages. That means a `main()` function should usually return `0`, `1`, `2`, or `None`, not `"all good"`.

| `main()` Return Value | What Usually Happens | Good Use |
|---|---|---|
| `0` | Success exit status | Command completed normally |
| `2` | Non-zero failure status | Usage or validation error |
| `None` | Success exit status | Simple script that just finishes |
| `"problem text"` | Printed as an error message with exit status `1` | Usually avoid for beginner CLIs |

## 🧭 Design Review: Module Boundaries

Before a project grows, ask what each module is allowed to know.

| Question | Good Answer | Warning Sign |
|---|---|---|
| Who decides categories? | `planner.py` | CLI repeats category rules |
| Who reads command-line arguments? | `cli.py` | Planner imports `argparse` |
| Who changes files? | A narrow apply function after preview | Importing a module moves files |
| Who formats user-facing summaries? | `reports.py` or CLI edge | Every helper prints directly |
| Who owns tests? | `tests/` imports pure functions | Tests run the whole CLI for every detail |

For Month 02, the important architecture is not complicated. The important habit is that lower-level logic should not know about the terminal. The planner should be usable from a CLI today, tests this month, and a GUI or web app later.

## ⚠️ Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Running a package module from the wrong folder | `ModuleNotFoundError` | Run from the project root |
| Putting print/input code at import time | Tests print or ask for input unexpectedly | Put runtime behavior inside `main()` |
| Naming a file after a standard library module | Imports the wrong file | Avoid names like `json.py`, `pathlib.py`, `argparse.py` |
| Using wildcard imports | Unclear name sources | Import the module or specific names |
| Creating circular imports | Import errors or partially loaded modules | Move shared logic into a lower-level module |
| Hiding important work in `__init__.py` | Importing the package has surprising behavior | Keep `__init__.py` small and boring |
| Testing only `python organizer/cli.py` | Package-name imports break later | Also test `python -m organizer.cli` from the project root |
| Fixing imports by mutating `sys.path` everywhere | Project works only by accident | Fix the folder layout and run command first |

## 💡 Reminder

Importable code should be calm. It should define tools, not immediately start doing work.

## 🧼 Clean-Code Lens

- Put reusable calculation in importable functions.
- Put command-line behavior inside `main()`.
- Keep imports at the top of the file unless there is a clear reason.
- Avoid module names that shadow standard-library modules.
- Use package paths that describe the project, such as `organizer.planner`.
- Keep `__init__.py` focused on package identity or deliberate public exports.
- Return values from helpers instead of printing from every layer.
- Treat import-time file changes, network calls, prompts, and logging setup as design smells.
- Prefer a thin entry point that calls testable functions.

## 🔬 Advanced Lab: Import Failure Investigation

Use this checklist when a module import fails:

| Observation | What to Inspect | Likely Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'organizer'` | Current folder and run command | Run from the project root with `python -m organizer.cli` |
| Wrong module seems imported | Local filenames and package names | Rename files that shadow standard-library modules |
| Import triggers output or prompts | Top-level statements in the imported file | Move runtime behavior into `main()` |
| Circular import error | Two modules importing each other | Move shared logic into a third lower-level module |
| Tests pass only from one folder | Test command and package layout | Standardize on project-root commands |
| Edited code does not seem to change in a REPL | Cached imported module | Restart the session or use `importlib.reload()` intentionally |
| `python -m organizer` fails | Missing or broken `__main__.py` | Add a tiny package entry point that delegates to `main()` |

### Seminar Prompts

Discuss these with a peer, mentor, or future self:

1. Which functions in the file organizer should be importable without touching the filesystem?
2. What should happen if someone imports `organizer.cli` inside a test?
3. Why is changing `sys.path` inside application code usually a weaker fix than correcting the project layout?
4. What names should the package expose publicly, and what names should stay internal?
5. How would your design change if the same planner later powered a desktop app?
6. Which module-level values are safe constants, and which ones should be created later inside functions?

### Review Rubric

| Level | Evidence |
|---|---|
| Needs work | Importing a module prints, prompts, moves files, or depends on the current terminal. |
| Solid beginner | Reusable functions live outside `main()`, and the CLI can run with `python -m`. |
| Job-ready habit | Tests import pure logic, CLI orchestration is thin, and module names avoid shadowing. |
| Strong portfolio evidence | The README explains how to run the module, test it, and diagnose common import failures. |

## 🧪 Practice Tasks

1. Add three more file extensions to `CATEGORY_BY_EXTENSION`.
2. Create `organizer/reports.py` with a function that formats one summary line.
3. Import that summary function into `organizer/cli.py`.
4. Run the CLI with `python -m organizer.cli`.
5. Rename a module badly, such as `json.py`, then explain why that name is dangerous before changing it back.
6. Write a tiny `run(argv)` function that can be called from a test without reading the real terminal.
7. Make a short import-failure note: symptom, likely cause, and fix command.
8. Add `organizer/__main__.py` that delegates to `cli.main()` and compare `python -m organizer` with `python -m organizer.cli`.
9. In a REPL, import a module, edit it, and explain why the old behavior may remain until restart or deliberate reload.

## ✅ Knowledge Check

1. What is a module?
2. Why is `main()` useful in a Python file?
3. What problem does `if __name__ == "__main__"` prevent?
4. Why should wildcard imports be avoided in project code?
5. What is `__main__.py` used for in a package, and why should it stay small?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: suffix keys, lowercase, category names, extension coverage
END

TASK 2
BEGIN
  CONSIDER: function name, one responsibility, returns text instead of printing
END

TASK 3
BEGIN
  CONSIDER: from organizer.reports import name, call inside main
END

TASK 4
BEGIN
  CONSIDER: project root, python -m organizer.cli, package path
END

TASK 5
BEGIN
  CONSIDER: standard library shadowing, import search path, confusing error
END

TASK 6
BEGIN
  CONSIDER: argv parameter, return code, no real terminal dependency
END

TASK 7
BEGIN
  CONSIDER: error message, current folder, module name, python -m command
END

TASK 8
BEGIN
  CONSIDER: from .cli import main, tiny entry point, SystemExit, package run command
END

TASK 9
BEGIN
  CONSIDER: import cache, same interpreter session, restart versus deliberate reload
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: Python file, entry point, __main__.py, import side effects, wildcard import, package boundary, import cache
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: Modules](https://docs.python.org/3.14/tutorial/modules.html)
- [Python 3.14 Tutorial: Packages](https://docs.python.org/3.14/tutorial/modules.html#packages)
- [Python 3.14 Language Reference: The Import System](https://docs.python.org/3.14/reference/import.html)
- [Python 3.14 `runpy` documentation](https://docs.python.org/3.14/library/runpy.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- A module is a Python file that can be reused through imports.
- A package is a folder of modules.
- Importable code should define functions and data without surprise side effects.
- `main()` separates starting behavior from reusable logic.
- `python -m package.module` is a professional way to run package code.
- Import failures are easier to debug when you separate name, location, and side-effect problems.
- A thin entry point makes CLI code easier to test and reuse.
