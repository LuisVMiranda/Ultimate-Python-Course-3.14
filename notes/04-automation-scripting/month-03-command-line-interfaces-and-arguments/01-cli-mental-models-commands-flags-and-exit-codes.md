# 01 - CLI Mental Models, Commands, Flags, and Exit Codes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a command-line interface is in everyday language.
- Identify commands, positional arguments, options, flags, and exit codes.
- Design a small CLI contract before writing code.
- Keep user-facing command behavior predictable and safe.
- Recognize why automation tools should report success and failure clearly.

## 🧠 Layman Explanation

A command-line interface, often shortened to CLI, is a way to talk to a program with typed instructions. Instead of clicking a button, you write a small sentence such as `reportpack scan reports --format markdown`.

Think of a CLI like ordering at a service counter. The command is what you want done, the arguments are the details, and the exit code is the receipt that says whether the request worked.

> Key mental model: a CLI is a written contract between a human, a script, and the operating system.

## 🌍 Why This Matters

Automation work often runs without a person watching every line. A scheduled job, CI task, backup checker, or data cleanup tool needs a reliable way to receive inputs and report outcomes.

In real jobs, a useful CLI is not just "a script with variables at the top." It has a predictable interface, helpful errors, and safety defaults. Other people should be able to run it from a README, from a scheduled task, or from another tool without editing the source code.

## 📚 Concept Walkthrough

| CLI Part | Plain Meaning | Example | Professional Habit |
|---|---|---|---|
| Program name | The tool being run | `reportpack` | Keep it short and memorable. |
| Command | The action to perform | `scan` | Use verbs for actions. |
| Positional argument | Required value by position | `reports/` | Use for the main target. |
| Option | Named setting with a value | `--format markdown` | Prefer long names for clarity. |
| Flag | On/off switch | `--write` | Avoid dangerous flags as defaults. |
| Exit code | Numeric result for the shell | `0`, `2`, `1` | Return consistent meanings. |

Exit codes are especially important for automation. A human can read an error message, but a scheduled job usually checks the number returned by the program.

| Exit Code | Meaning In This Course |
|---:|---|
| `0` | Success |
| `2` | User input or validation problem |
| `1` | Unexpected failure |

## 💻 Code Example

This first example does not use `argparse` yet. It shows the shape of a CLI contract: a function accepts arguments, returns an exit code, and avoids hidden terminal behavior inside the business logic.

```python
SUCCESS = 0
USAGE_ERROR = 2


def run_preview(arguments: list[str]) -> int:
    if not arguments:
        print("Usage: preview NAME")
        return USAGE_ERROR

    name = arguments[0].strip()
    if not name:
        print("Name cannot be empty.")
        return USAGE_ERROR

    print(f"Previewing work for {name}.")
    return SUCCESS


if __name__ == "__main__":
    example_exit_code = run_preview(["monthly-report"])
    print(f"Exit code: {example_exit_code}")
```

This example is intentionally small. The important habit is that the program does not silently continue after invalid input. It tells the user what is wrong and returns a code that another automation system can understand.

## ⚠️ Common Mistakes

- Treating a CLI like a personal scratchpad instead of a public contract.
- Asking for interactive input when the tool should be scriptable.
- Returning success after a validation error.
- Using short unclear flags such as `-x` when a long name like `--write` would be safer.
- Mixing parsing, file changes, printing, and calculations in one large function.
- Making the default action destructive.

## 💡 Reminder

Design the command before writing the implementation. A clear command shape prevents confused code later.

## 🧼 Clean-Code Lens

- Give commands action-oriented names.
- Prefer explicit options over hidden constants.
- Keep the default mode safe, such as preview or dry run.
- Return consistent exit codes.
- Separate command parsing from the work the command performs.
- Print enough information for review without leaking private paths or records.

## 🧪 Practice Tasks

1. Sketch a CLI contract for a tool that counts rows in CSV files.
2. Choose safe exit codes for success, bad input, and unexpected failure.
3. Rewrite a personal script idea so it accepts arguments instead of editing variables inside the file.
4. Identify which options should be flags and which should require values.
5. Write a one-paragraph usage note for a dry-run-first automation command.

## ✅ Knowledge Check

1. What is the difference between a positional argument and an option?
2. Why should automation tools return exit codes?
3. Why is a preview or dry-run mode safer as a default?
4. What makes a flag different from an option with a value?
5. Why should parsing stay separate from business logic?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: required target, named setting, shell automation, no side effect by default, on/off switch, separation of concerns
END

PRACTICE
BEGIN
  PLAN: command name, required input, optional settings, safe default, exit meanings
  WATCH: destructive defaults, unclear flags, hidden configuration
END
```

## 🔗 Resources

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `sys` documentation](https://docs.python.org/3.14/library/sys.html)
- [Python 3.14 Tutorial: Command line](https://docs.python.org/3.14/tutorial/stdlib.html#command-line-arguments)

## 🧭 Takeaways

- A CLI is a contract, not just a way to launch a file.
- Arguments make scripts reusable without editing source code.
- Exit codes let shells, schedulers, and CI systems understand outcomes.
- Safe automation tools preview before changing files.
- Clean CLI design makes later testing and documentation easier.
