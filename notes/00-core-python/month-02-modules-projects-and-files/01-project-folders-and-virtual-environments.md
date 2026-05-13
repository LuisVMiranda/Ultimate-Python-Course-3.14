# 01 - Project Folders and Virtual Environments

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why professional Python work uses a project folder.
- Create a virtual environment with Python 3.14.
- Understand what belongs inside project code and what belongs inside `.venv`.
- Run setup checks before writing project logic.
- Avoid common dependency and environment mistakes.

## 🧠 Layman Explanation

A project folder is a labeled box for one job. If you are organizing tax papers, school papers, and receipts, you do not throw everything into one drawer and hope you can find it later. You put related items together.

A virtual environment is a separate tool shelf for that one project. It lets the project use its own Python tools without mixing them with every other project on the computer.

> Mental model: the project folder holds your work; the virtual environment holds the tools your work uses.

## 🌍 Why This Matters

In real jobs, developers move projects between computers, teammates, CI systems, and production servers. A project that only works on one messy laptop is fragile. A project with a clear folder structure and repeatable setup is easier to review, test, fix, and hand off.

This month starts with structure because the capstone is no longer one loose script. It is a small tool with modules, tests, and safe file operations.

## 📚 Core Vocabulary

| Term | Layman Meaning | Professional Meaning |
|---|---|---|
| Project folder | One box for one job | Directory that contains code, tests, docs, and config |
| Virtual environment | Private tool shelf | Isolated Python environment for one project |
| Dependency | A tool your project uses | Installed package or library needed by the project |
| Activation | Pointing the terminal at the tool shelf | Updating the shell so `python` and scripts come from the environment |
| Recreate | Build the shelf again | Delete and rebuild a disposable environment from setup instructions |

## 💻 Starting Layout

For this month, use a project folder like this:

```text
file_organizer/
  README.md
  organizer/
    __init__.py
    planner.py
    cli.py
  tests/
    test_planner.py
  sample_files/
```

The names matter:

| Path | Purpose |
|---|---|
| `organizer/` | The application package |
| `planner.py` | Pure planning logic that is easy to test |
| `cli.py` | Command-line input and output |
| `tests/` | Test files |
| `sample_files/` | Practice files to organize |

## 🧭 Professional Boundary Map

A project folder is not only a place to save files. It is a boundary that tells future readers what is source code, what is generated, what is private, and what can be recreated. This matters before the project becomes large. A messy two-file script often becomes a messy twenty-file script unless the boundary is clear from the start.

| Boundary | Belongs There | Does Not Belong There | Review Question |
|---|---|---|---|
| Source package | Importable Python modules | Terminal-only setup notes | Can another file import this safely? |
| Tests | Repeatable behavior checks | Personal one-time experiments | Can CI or a teammate run this? |
| Sample data | Fictional practice inputs | Private documents or secrets | Would this be safe to share? |
| Generated output | Reports created by the tool | Hand-written source code | Can this be deleted and rebuilt? |
| Virtual environment | Installed tools | Project logic | Can this be recreated from instructions? |

> Professional habit: before asking "does the code run?", ask "can someone else understand what each folder is allowed to contain?"

For the file organizer, this means `organizer/planner.py` should hold decisions, `organizer/cli.py` should handle command-line interaction, and `sample_files/` should contain only safe practice files. A real user's Downloads folder is not test data.

## 🧪 Create A Virtual Environment

From inside the project folder, create the environment with a command that clearly targets Python 3.14. On Windows, the launcher form is the safest when more than one Python may be installed:

```powershell
py -3.14 -m venv .venv
```

If your shell already resolves `python` to the verified Python 3.14 interpreter, the equivalent command is:

```text
python -m venv .venv
```

On Windows PowerShell, activate it with:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Then confirm which Python is running:

```powershell
python --version
python -c "import sys; print(sys.prefix); print(sys.base_prefix)"
```

If `sys.prefix` is different from `sys.base_prefix`, Python is running inside a virtual environment.

For the rest of this lesson, `python` means "the interpreter command you have already proved is Python 3.14." On Windows, if that is still ambiguous, keep using `py -3.14` before activation or call `.\.venv\Scripts\python.exe` directly after creation.

### What A Fresh Python 3.14 Environment Contains

The current Python 3.14 `venv` documentation describes a few defaults that are worth knowing before you install anything:

| Item | What You Should Expect | Why It Matters |
|---|---|---|
| `pyvenv.cfg` | A config file with the base Python location and environment settings | Useful evidence when you need to prove where the environment came from |
| `Scripts/` on Windows or `bin/` on POSIX | The environment's Python executable and helper scripts | This is the folder activation prepends to `PATH` |
| `site-packages` | A project-local package install location | Packages installed here do not need to pollute every other project |
| `pip` | Installed by default unless you create the environment with `--without-pip` | You can verify package-install provenance immediately |
| `.gitignore` | Created for Git by default in modern `venv` | Helps keep the disposable environment out of source control |
| `setuptools` | No longer assumed as a core `venv` dependency | Do not assume every fresh environment already has every packaging helper |

This matters because "I created `.venv`" is not the same as "I understand what it created." Professional setup work is evidence-based. You should be able to point at the interpreter, the package-install location, and the files that make the environment disposable.

### Interpreter Provenance Check

"Provenance" means where something came from. In setup work, interpreter provenance answers: which Python executable is running this command, and which base Python created it?

Create `interpreter_check.py`:

```python
from pathlib import Path
import sys


def interpreter_report() -> dict[str, str | bool]:
    executable = Path(sys.executable)

    return {
        "python_version": sys.version.split()[0],
        "executable": str(executable),
        "prefix": sys.prefix,
        "base_prefix": sys.base_prefix,
        "inside_virtual_environment": sys.prefix != sys.base_prefix,
        "executable_exists": executable.exists(),
    }


def main() -> None:
    for key, value in interpreter_report().items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
```

This is more useful than checking only `python --version`. Two different interpreters can both report Python 3.14, while only one belongs to the current project environment.

### Installer Provenance Check

Interpreter provenance is only half the story. Beginners often prove the right `python`, then accidentally use the wrong `pip`. The safer habit is to ask the active interpreter to run `pip` for you.

```powershell
python -m pip --version
python -m pip list
```

If activation is blocked or you want even stronger evidence, call the environment's interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip --version
```

| Command | What It Proves | Why It Is Safer |
|---|---|---|
| `pip --version` | Which `pip` command the shell happened to find | Can point at the wrong interpreter |
| `python -m pip --version` | Which `pip` belongs to the current `python` command | Keeps installer provenance tied to interpreter provenance |
| `.\.venv\Scripts\python.exe -m pip --version` | Which `pip` belongs to this exact environment | Works even when activation is unavailable or misleading |

> Professional habit: install packages through the interpreter you just proved, not through whatever `pip` name your shell resolves first.

## 🔐 Activation Is A Convenience, Not The Proof

Activation changes your shell so that `python` and installed command scripts are found from `.venv` first. It does not make the environment magically portable, and it is not the only way to run the environment's Python.

| Situation | Good Check | Why |
|---|---|---|
| You just activated `.venv` | Run `python -c "import sys; print(sys.prefix)"` | Confirms what the shell resolves |
| A script runs from an editor | Print or inspect `sys.executable` | Editors may choose a different interpreter |
| A teammate cloned the project | Recreate `.venv` from documented commands | Environments contain machine-specific paths |
| A CI job runs tests | Use explicit setup steps | CI starts from a clean machine |

The official `venv` documentation explains that activation prepends the environment's script directory to `PATH`. It also notes that environments should be recreated instead of moved, because installed scripts can contain absolute interpreter paths.

### Reproducibility Lives In The Repo, Not In `.venv`

The environment is disposable only if the project explains how to rebuild it. That explanation belongs in the repository:

- Keep create, activate, check, and test commands in `README.md`.
- If the project later adds third-party packages, record them in a repo-visible dependency file or in documented install commands.
- If the project is still standard-library-only, say that explicitly so a teammate does not waste time hunting for missing package names.

For Month 02, a strong setup note can be short:

```text
Setup:
1. python -m venv .venv
2. Activate the environment with the command for your platform shown above.
3. python check_setup.py
4. This project currently uses only the Python standard library.
```

That note is simple, but it is enough to recreate the environment without trusting memory. Later months will formalize dependency files and packaging in more detail.

## 🧭 What Goes Where

| Item | Store In Project Folder? | Store In `.venv`? | Why |
|---|---:|---:|---|
| Your `.py` files | Yes | No | Your code should be visible and portable |
| Tests | Yes | No | Tests are part of the project |
| Installed tools | No | Yes | Tools can be recreated |
| Sample data | Yes, if safe | No | Practice files should be reviewable |
| Secrets | No | No | Secrets need separate secure handling |

⚠️ Do not put your own code inside `.venv`. A virtual environment is disposable. If it breaks, you should be able to delete it and recreate it.

The `.venv` folder may contain a `pyvenv.cfg` file, interpreter binaries or links, package directories, and installed command scripts. Those files are environment machinery, not curriculum project evidence. The project evidence is the code, tests, README, and safe sample data that remain after `.venv` is deleted.

## 💻 A Setup Check Script

Create `check_setup.py` in the project folder and run it from the project root:

```python
from pathlib import Path
import subprocess
import sys


def pip_summary() -> str:
    result = subprocess.run(
        [sys.executable, "-m", "pip", "--version"],
        capture_output=True,
        text=True,
        check=False,
    )
    output = (result.stdout or result.stderr).strip()
    return output or "pip version unavailable"


def describe_environment() -> list[str]:
    project_folder = Path.cwd()
    in_virtual_environment = sys.prefix != sys.base_prefix
    project_checks = {
        "README.md": (project_folder / "README.md").exists(),
        "organizer/": (project_folder / "organizer").is_dir(),
        "tests/": (project_folder / "tests").is_dir(),
        "project .venv/pyvenv.cfg": (project_folder / ".venv" / "pyvenv.cfg").exists(),
    }

    lines = [
        f"Python: {sys.version.split()[0]}",
        f"Executable: {sys.executable}",
        f"Project folder: {project_folder}",
        f"Virtual environment active: {in_virtual_environment}",
        f"Pip summary: {pip_summary()}",
    ]

    for label, exists in project_checks.items():
        lines.append(f"{label}: {exists}")

    return lines


def main() -> None:
    for line in describe_environment():
        print(line)


if __name__ == "__main__":
    main()
```

Run it:

```powershell
python check_setup.py
```

This script does not install anything or change files. It only reports the current setup.

The only advanced-looking part is `subprocess.run(...)`. In this lesson, you do not need to master subprocesses yet. The script uses it for one narrow, read-only question: "if I ask this exact interpreter to run `-m pip --version`, what installer does it report?" The deeper subprocess workflow belongs to a later part of the course.

### Why This Check Is Stronger

| Check | What It Proves | Why It Helps |
|---|---|---|
| `sys.executable` | The exact interpreter path | Distinguishes one Python install from another |
| `python -m pip --version` through `sys.executable` | The package installer tied to that interpreter | Catches "right Python, wrong pip" mistakes |
| `project .venv/pyvenv.cfg` exists | The local project environment folder is a real `venv` | Confirms you are not just standing in a folder named `.venv` |
| `README.md`, `organizer/`, and `tests/` exist | The project layout is present | Turns setup advice into observable evidence |

A check like this is still intentionally small. It does not promise your project is correct. It proves that the environment and the project shape match the setup story you are telling.

## 🧪 Setup Failure Investigation Lab

When a beginner says "Python is broken," a professional developer gathers evidence before reinstalling tools. Use this investigation order:

| Symptom | First Evidence To Collect | Likely Cause |
|---|---|---|
| `python` runs the wrong version | `sys.executable`, `sys.version` | Shell PATH points at another interpreter |
| Tests cannot import `organizer` | Current folder, package layout, command used | Running from the wrong directory or missing package file |
| Activation script is blocked on Windows | Exact PowerShell error | Execution policy or wrong shell |
| Package installs disappear | `sys.prefix`, `sys.executable`, `python -m pip --version` | Installed into a different environment |
| Teammate cannot run the project | README setup steps, Python version | Missing reproducible setup instructions |

Practice the investigation with fictional evidence before changing anything on your machine:

```python
def diagnose_environment(evidence: dict[str, str]) -> str:
    if evidence["prefix"] == evidence["base_prefix"]:
        return "not inside a virtual environment"
    if ".venv" not in evidence["executable"].lower():
        return "virtual environment reported, but executable path looks unexpected"
    return "project virtual environment appears active"


sample = {
    "command": "python check_setup.py",
    "executable": "C:/projects/file_organizer/.venv/Scripts/python.exe",
    "prefix": "C:/projects/file_organizer/.venv",
    "base_prefix": "C:/Python314",
}

print(diagnose_environment(sample))
```

This small diagnostic is intentionally conservative. It does not promise the whole project is correct. It only explains the environment evidence it was given.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Saving code inside `.venv` | The code may be deleted with the environment | Keep code in normal project folders |
| Sharing a global Python setup for every project | One project can break another | Use one virtual environment per project |
| Checking `.venv` into source control | Large, machine-specific files pollute the project | Recreate `.venv` from setup commands |
| Using plain `pip` without proving the interpreter | Packages land in the wrong environment | Prefer `python -m pip ...` after verifying `sys.executable` |
| Starting with many packages | More moving parts before the basics are clear | Use the standard library first |
| Ignoring setup checks | Errors become harder to diagnose | Verify version, folder, and environment |
| Treating activation text as proof | The shell prompt can be misleading | Check `sys.executable` and `sys.prefix` |
| Moving `.venv` to another folder | Installed scripts can keep old absolute paths | Recreate the environment in the new location |
| Assuming every fresh environment includes `setuptools` | Later packaging commands may fail or differ from expectations | Check what the environment actually contains before relying on packaging helpers |
| Mixing private files with samples | Practice data may be shared later | Use fictional sample files only |

## 💡 Reminder

A professional setup is not fancy. It is predictable, disposable, and easy to explain.

## 🧼 Clean-Code Lens

- Keep setup commands in the project `README.md`.
- Keep project code outside the virtual environment.
- Prefer one small package folder over many loose scripts.
- Use `Path` for filesystem paths instead of manual string joining.
- Verify the active Python version before debugging project code.
- Install packages with `python -m pip ...` so the installer stays tied to the proven interpreter.
- Keep setup diagnostics read-only; they should report facts, not mutate the machine.
- Keep reproducibility evidence in the repo: README commands, ignored `.venv`, and later a dependency record when packages are added.
- Separate reusable setup checks from one-off terminal experiments.

## 📋 Project Setup Review Rubric

Use this rubric before the Month 02 capstone. A reviewer should be able to answer "yes" to each line without asking you to explain missing context verbally.

| Area | Strong Evidence | Weak Evidence |
|---|---|---|
| Structure | Package, tests, README, and sample files have clear roles | Many loose scripts in one folder |
| Reproducibility | README explains create, activate, check, and test steps | Setup depends on memory |
| Safety | Sample files are fictional and safe to share | Real personal files appear in examples |
| Environment | `.venv` is disposable, ignored, and contains `pyvenv.cfg` evidence | Code or notes are stored inside `.venv` |
| Provenance | `python`, `sys.executable`, and `python -m pip` all point to the same environment story | The interpreter and installer are treated as separate mysteries |
| Debuggability | Setup script reports interpreter facts, pip provenance, and project layout evidence | Errors are handled by guessing |

### Seminar Prompts

1. If a project runs only when launched from one editor, is that a code problem, an environment problem, or both?
2. Should a beginner project use a `src/` layout immediately, or is a direct package folder clearer at this stage?
3. What setup evidence would you ask for before helping a teammate debug an import failure?
4. Why is "delete and recreate `.venv`" safer than trying to repair every file inside it?

## 🧪 Practice Tasks

1. Create the `file_organizer/` folder structure shown above.
2. Create and activate `.venv`.
3. Add `check_setup.py` and run it.
4. Write three setup commands in `README.md`: create environment, activate environment, run setup check.
5. Delete and recreate `.venv` to prove the environment is disposable.
6. Add `interpreter_check.py` and compare `sys.executable`, `sys.prefix`, and `sys.base_prefix`.
7. Run `python -m pip --version` and explain why that command is stronger than plain `pip --version`.
8. Confirm whether `.venv/.gitignore` and `.venv/pyvenv.cfg` exist, then explain what each file proves.
9. Write a short "setup troubleshooting" note for one fictional failure: wrong Python version, blocked activation, or import failure.

## ✅ Knowledge Check

1. What is the difference between a project folder and a virtual environment?
2. Why should your own code not live inside `.venv`?
3. What does `sys.prefix != sys.base_prefix` help you check?
4. Why is `python -m pip` usually safer than plain `pip` during setup?
5. What setup information should a project `README.md` include if the environment must be recreated later?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: package folder, tests folder, sample files, README
END

TASK 2
BEGIN
  CONSIDER: python -m venv .venv, activation command, platform difference
END

TASK 3
BEGIN
  CONSIDER: sys.version, sys.prefix, sys.base_prefix, Path.cwd
END

TASK 4
BEGIN
  CONSIDER: reproducible setup, exact commands, short explanations
END

TASK 5
BEGIN
  CONSIDER: delete .venv only, recreate tools, code remains outside
END

TASK 6
BEGIN
  CONSIDER: executable path, active prefix, base interpreter, environment evidence
END

TASK 7
BEGIN
  CONSIDER: interpreter provenance, installer provenance, shell ambiguity, python -m pip
END

TASK 8
BEGIN
  CONSIDER: pyvenv.cfg, .gitignore, environment metadata, disposable setup
END

TASK 9
BEGIN
  CONSIDER: symptom, evidence, likely cause, next safe check
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: work vs tools, disposable environment, active interpreter, installer provenance, reproducibility, setup commands
END
```

## 🔗 Resources

- [Python 3.14 `venv` documentation](https://docs.python.org/3.14/library/venv.html)
- [Python 3.14 Tutorial: Virtual Environments and Packages](https://docs.python.org/3.14/tutorial/venv.html)
- [Python 3.14 Installing Python Modules](https://docs.python.org/3.14/installing/index.html)
- [Python 3.14 `sys` documentation](https://docs.python.org/3.14/library/sys.html)
- [Python 3.14 Tutorial: Modules](https://docs.python.org/3.14/tutorial/modules.html)
- [Python Packaging User Guide: Virtual Environments](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/)

## 🧭 Takeaways

- A project folder contains code, tests, docs, and safe sample files.
- A virtual environment contains project-specific tools.
- `.venv` should be easy to delete and recreate.
- Setup checks should prove interpreter provenance, installer provenance, and project layout.
- Clear structure makes later modules and tests easier.
- `python -m pip` is safer than plain `pip` because it stays tied to the interpreter you just verified.
- Activation helps the shell find the right interpreter, but `sys.executable` and `sys.prefix` provide stronger evidence.
- Professional setup work is part architecture, part documentation, and part debugging discipline.
