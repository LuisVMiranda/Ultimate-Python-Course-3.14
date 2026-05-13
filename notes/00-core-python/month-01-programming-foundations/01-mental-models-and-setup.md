# 01 - Mental Models and Setup

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a program is in everyday language.
- Describe the difference between code, the interpreter, the terminal, a file, and output.
- Run Python 3.14 interactively and from a `.py` file.
- Collect setup evidence with `sys.version`, `sys.executable`, and `Path.cwd()`.
- Organize a beginner workspace so files stay findable and safer to test.
- Troubleshoot basic startup failures without guessing randomly.

## 🧠 Layman Explanation

A program is a recipe for a computer. The recipe must be precise because computers do not "get the idea" the way people do. If you tell a person "make coffee," they fill in missing details. If you tell a computer "make coffee" without explaining every step, it cannot guess what you mean.

Python is the language we use to write the recipe. The Python interpreter is the reader that follows the recipe step by step. The terminal is the text window where you ask the interpreter to do work.

> Mental model: code is the instruction, Python is the reader, and the terminal is the conversation window where you ask Python to do work.

This sounds simple, but it prevents a common beginner mistake: blaming "Python" for every failure. Sometimes the code is wrong. Sometimes the command is wrong. Sometimes the file is in the wrong folder. The first professional habit is learning which layer failed.

## 🌍 Why This Matters

Every professional Python use case starts here. Web servers, data pipelines, AI tools, automation scripts, finance reports, security scanners, games, and desktop apps are all made of instructions that Python can read.

If you understand how a tiny Python file runs, you understand the first link in every bigger system. You also build the debugging habit that real jobs require:

- prove which interpreter ran,
- prove which folder the command used,
- prove which file Python executed,
- and prove what output or error actually happened.

Professionals trust evidence before assumptions. That habit starts in the first week, not in an advanced course.

## 📚 Core Vocabulary

| Term | Layman Meaning | Professional Meaning |
|---|---|---|
| Program | A recipe for the computer | A set of instructions that can be executed |
| Code | Written instructions | Text written in a programming language |
| Python | The language and tool that runs it | A programming language and runtime |
| Interpreter | The recipe reader | Software that executes Python code |
| Terminal | A command window | A text interface for running commands |
| Output | What the program says back | Data displayed, saved, returned, or sent |
| Current working directory | The folder the terminal is "standing in" | The starting folder that relative paths are resolved from |
| Script | A saved Python file | Source code executed from a file such as `python script.py` |

## 🧭 The Layers Of A Program Run

When you type a Python command, several layers cooperate:

| Layer | Responsibility | Beginner Question | Common Failure |
|---|---|---|---|
| File system | Stores your files | Where is my file saved? | You saved the file in a different folder |
| Terminal shell | Receives your command | Which folder am I in? | You ran the command from the wrong place |
| Operating system | Starts the Python executable | Which `python` command got used? | `python` is missing or points to a different install |
| Python interpreter | Reads and executes source code | Which version is running? | Wrong version or broken command |
| Your program | Performs the actual work | What behavior or error happened? | Bug in the code or bad input |

This table explains why "my code does not run" is often too vague to be useful. A better report is:

> "I ran `python hello_python.py` in `month_01_practice`, Python 3.14.5 started, and the file path was correct, but line 2 raised `NameError`."

That report contains evidence, not panic.

## 💻 First Program

Create a file named `hello_python.py` and write:

```python
print("Hello, Python 3.14!")
print("I am learning how programs run.")
```

Run it from the terminal:

```powershell
python hello_python.py
```

If you are on Windows and the Python launcher is installed, this may also work:

```powershell
py hello_python.py
```

If you are on a Unix-like system, the exact command may be:

```bash
python3.14 hello_python.py
```

The important idea is not memorizing one command forever. The important idea is knowing which interpreter command exists on your machine and proving that it points to Python 3.14.

## 🧪 Setup Health Checks

Before starting a serious project, developers check their tools.

```powershell
python --version
python -c "import sys; print(sys.version)"
python -c "import sys; print(sys.executable)"
python -c "from pathlib import Path; print(Path.cwd())"
```

These commands answer different questions:

| Check | What It Proves | Why It Matters |
|---|---|---|
| `python --version` | which version command was found | catches wrong-version problems early |
| `sys.version` | fuller interpreter build information | shows the actual runtime details |
| `sys.executable` | the interpreter path | proves which Python installation ran |
| `Path.cwd()` | the current working directory | explains where relative file lookups begin |

You want the version output to show Python 3.14.x. If it does not, do not continue pretending your environment is ready.

## 💻 A Small Environment Diagnostic Script

Tiny scripts are better than vague guesses. Save this as `startup_check.py`:

```python
from pathlib import Path
import sys


def describe_environment() -> None:
    print(f"Python version: {sys.version.split()[0]}")
    print(f"Interpreter path: {sys.executable or 'Unavailable'}")
    print(f"Current folder: {Path.cwd()}")
    print(f"Script folder: {Path(__file__).resolve().parent}")


describe_environment()
```

This script teaches four useful habits:

| Habit | Why It Helps |
|---|---|
| Print the version | Confirms which Python actually ran |
| Print the interpreter path | Distinguishes one install from another |
| Print `Path.cwd()` | Explains where relative paths start |
| Print the script folder | Shows where the file itself lives |

Notice that `Path.cwd()` and `Path(__file__).resolve().parent` are not always the same. That difference becomes important the moment your program starts reading files.

## 🗂️ Working With A Project Folder

A beginner often saves files anywhere. A professional keeps related work together.

Example project layout:

```text
month_01_practice/
  README.md
  hello_python.py
  startup_check.py
  experiments/
    numbers_demo.py
    loops_demo.py
```

This structure helps because:

- files stay findable,
- experiments do not mix with later projects,
- README notes can record what each file is for,
- and you are less likely to run code against the wrong folder by accident.

### Workspace Rules Worth Learning Early

| Rule | Reason |
|---|---|
| Keep one course workspace | reduces lost-file confusion |
| Avoid spaces in Python filenames | avoids awkward command mistakes |
| Use lowercase, readable names | improves scanning and consistency |
| Separate experiments from main scripts | keeps projects easier to review |
| Store only fictional practice data | avoids privacy and security mistakes |

## 🔍 Interactive Mode Versus Script Mode

Python can run in more than one way.

| Mode | Example | Good Use | Weak Use |
|---|---|---|---|
| Interactive mode | `python` then `>>> print("hi")` | quick experiments and tiny checks | long programs you need to save |
| Script mode | `python hello_python.py` | repeatable work stored in a file | one-off calculations you will never reuse |
| Command mode | `python -c "print('hi')"` | tiny checks from the terminal | multi-step beginner projects |

For Month 01, script mode is the main habit you want. It creates a real file you can rerun, inspect, fix, and discuss with someone else.

> Setup rule: if the work matters enough to debug, it matters enough to save in a file.

## 🎓 Degree-Level Extension: Evidence-Based Setup Thinking

A stronger learner does not stop at "it works on my computer." They ask:

- Which interpreter ran?
- Which folder was active?
- Which file was executed?
- Which evidence proves the environment is correct?
- Which failure belongs to setup versus code?

### A Reproducible Setup Note

When a setup bug appears, write a short record like this:

```text
SETUP CHECK
Command attempted:
Python version:
Interpreter path:
Current folder:
Script path:
Observed output:
Likely failure layer:
Next check:
```

This is the beginning of professional debugging. It lets another person reproduce your problem instead of guessing from memory.

### Why `sys.executable` Matters

Many machines have more than one Python install. A version check alone is helpful, but the interpreter path is stronger evidence because it shows which executable actually ran.

If `sys.executable` points somewhere unexpected, your command and your intention are not aligned yet.

### Why `Path.cwd()` Matters

Programs often use relative paths such as `notes.txt` or `data/tasks.json`. Relative paths begin from the current working directory, not automatically from the folder containing the script.

That means a program can fail even when the code is correct if you launch it from the wrong place. Month 01 is exactly when you want to learn this, because later months rely on file handling, imports, tests, and project layouts.

## ⚠️ Common Mistakes

| Mistake | What It Usually Means | Better Response |
|---|---|---|
| `python` is not recognized | Python is missing from your command path or the command name differs on your system | try `py` on Windows or `python3.14` / `python3` on Unix-like systems, then verify version |
| File not found | terminal is in the wrong folder or the filename is wrong | check `Path.cwd()` or use shell listing commands before editing code |
| Wrong Python version | another interpreter answered the command | print `sys.executable` and correct the command or installation |
| Missing quote or parenthesis | the source code is incomplete | slow down and match punctuation pairs carefully |
| Indentation error | spaces are inconsistent | keep indentation predictable and avoid mixing tabs and spaces |
| Output is different from expected | program ran, but logic or input is wrong | separate setup evidence from code-behavior debugging |

## 💡 Reminder

Run tiny checks before assuming your code is wrong. Sometimes the real problem is the command, the folder, the filename, or the interpreter path.

## 🧼 Clean-Code Lens

Even the first program can teach professional habits:

- Keep one experiment per file when learning.
- Name files after what they do.
- Print diagnostic information intentionally instead of scattering random debug prints.
- Save reusable checks in small helper functions when they start repeating.
- Keep course work inside a known workspace instead of running files from random folders.
- Treat fictional practice data as the default, not as an optional extra.

## 🧪 Practice Tasks

1. Create `daily_message.py` that prints today’s focus, one reminder, and one next action on separate lines.
2. Create `startup_check.py` that prints the Python version, interpreter path, current folder, and script folder.
3. Create a `month_01_practice/` folder and move your lesson files into it.
4. Open the terminal in the wrong folder on purpose, try to run a script, and write one sentence explaining the failure.
5. Run Python in interactive mode and test one `print()` call before exiting.
6. Write a short setup note that records one command, the observed output, and the likely failure layer.
7. Rename one vague filename such as `test.py` to something more descriptive such as `startup_check.py` or `daily_message.py`.
8. Explain to another learner why `Path.cwd()` and the script folder can differ.

## ✅ Knowledge Check

1. What is the difference between Python code and the Python interpreter?
2. Why does the terminal need to be in the correct folder before running a file?
3. What does `sys.executable` prove that `python --version` does not fully prove by itself?
4. When should you use interactive mode instead of a saved script?
5. Why is evidence-based setup debugging better than changing random lines of code?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: print, separate lines, clear message content
END

TASK 2
BEGIN
  CONSIDER: sys.version, sys.executable, Path.cwd(), script folder
  WATCH: readable output labels
END

TASK 3
BEGIN
  CONSIDER: one workspace, organized files, predictable paths
END

TASK 4
BEGIN
  CONSIDER: wrong folder, file-not-found evidence, current directory
END

TASK 5
BEGIN
  CONSIDER: interactive prompt, one quick experiment, exit
END

TASK 6
BEGIN
  CONSIDER: command, observed output, likely failure layer, next check
END

TASK 7
BEGIN
  CONSIDER: descriptive filename, future readability, project scanning
END

TASK 8
BEGIN
  CONSIDER: launch folder vs file location, relative paths, debugging impact
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: instructions vs runner, current directory, interpreter path evidence, experiment vs repeatable script, evidence before guessing
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: Using the Python Interpreter](https://docs.python.org/3.14/tutorial/interpreter.html)
- [Python 3.14 Command line and environment](https://docs.python.org/3.14/using/cmdline.html)
- [Python 3.14 `sys` documentation](https://docs.python.org/3.14/library/sys.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.cwd)
- [Python Downloads](https://www.python.org/downloads/)
- [Real Python: Python IDEs and Code Editors](https://realpython.com/python-ides-code-editors-guide/)

## 🧭 Takeaways

- A Python program runs across layers: file, terminal, operating system, interpreter, then program behavior.
- Setup problems and code problems are not the same kind of problem.
- `sys.version`, `sys.executable`, and `Path.cwd()` give strong evidence about your environment.
- Saved scripts are the default choice for work you want to repeat, debug, or review.
- Clean folder habits and fictional practice data make beginner projects safer and easier to understand.
